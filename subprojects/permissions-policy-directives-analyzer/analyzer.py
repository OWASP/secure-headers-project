#!/usr/bin/python
"""
Gather the directives and verify the support on FIREFOX and CHROMIUM.
"""

import json
import platform
import random
import re
import string
import sys
import threading
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from importlib.metadata import version
from typing import Any
from urllib.parse import parse_qs, quote, urlparse

import httpx
import json5
from playwright.sync_api import sync_playwright

########################################
# Constants
########################################
TEST_BROWSERS = ["firefox", "chromium"]
DIRECTIVE_CANARY_TO_DETECT_FALSE_POSITIVE_SUPPORT = f"dummy-canary-{''.join(random.choices(string.ascii_lowercase, k=8))}"
DIRECTIVES_TO_SKIP_BECAUSE_ARE_INVALID_NAMES = ["frobulate", "wildcards"]
DENY_ALLOWLISTS_EXPRESSION = "()"
EXECUTION_DATETIME_UTC = datetime.now(UTC).strftime("%Y-%m-%d %H:%M:%S")
DEFAULT_ENCODING = "utf-8"
TEST_HTML_CONTENT = b"<!DOCTYPE html><html><head><link rel='icon' href='data:,'></head><body></body></html>"
HTTP_REQUEST_TIMEOUT_IN_SECONDS = 20
# See https://github.com/mozilla-firefox/firefox/blob/fdd757a2e09c9471cddf383e64e631e4ce178499/modules/libpref/init/StaticPrefList.yaml#L4942-L4957
FIREFOX_USER_PREFS = {"dom.security.featurePolicy.webidl.enabled": True, "dom.security.featurePolicy.header.enabled": True, "dom.security.featurePolicy.experimental.enabled": True}
UNSUPPORTED_PATTERNS = (
    re.compile(r"unrecognized feature", re.IGNORECASE),
    re.compile(r"unknown feature", re.IGNORECASE),
    re.compile(r"permissions-policy.*(parse|invalid|unrecognized|unsupported)", re.IGNORECASE),
)
ANALYSIS_DATA_FILE = "analyze-data.json"

########################################
# Utilities classes for data carrying
########################################


@dataclass
class PermissionsPolicyDirective:
    name: str
    support_level: str = ""
    browsers_support: dict[str, bool] = field(default_factory=dict)
    browsers_test_results: dict[str, Any] = field(default_factory=dict)
    source: str = ""
    source_name: str = ""

    @property
    def key(self) -> str:
        return self.name.strip().lower()

    @property
    def is_supported_by_all_browsers(self) -> bool:
        # The bool(self.browsers_support) check matters because all() returns True for an empty collection.
        # Without it, a directive with no browser data would count as supported everywhere
        return bool(self.browsers_support) and all(self.browsers_support.values())

    def __eq__(self, other):
        if not isinstance(other, PermissionsPolicyDirective):
            return NotImplemented
        return self.key == other.key

    def __hash__(self):
        return hash(self.key)


##########################################
# Utilities classes for Playwright
##########################################

class DiagnosticAdapter:
    def attach(self, context, page):
        pass

    def detach(self):
        pass


class ChromiumCdpAdapter(DiagnosticAdapter):
    def __init__(self, entries: list[dict]):
        self.entries = entries
        self.cdp = None

    def attach(self, context, page):
        self.cdp = context.new_cdp_session(page)
        self.cdp.send("Log.enable")
        self.cdp.on("Log.entryAdded", self._on_log)

    def _on_log(self, params: dict):
        entry = params.get("entry", {})
        if entry.get("level") in ("error", "warning"):
            self.entries.append({"source": "cdp.Log", "level": entry.get("level"), "text": entry.get("text"), "url": entry.get("url"), })

    def detach(self):
        if self.cdp is not None:
            self.cdp.detach()
            self.cdp = None

##############################################
# Utilities functions to extract directives
##############################################


def extract_directives_collection_from_source_chromium() -> set[PermissionsPolicyDirective]:
    source_url = "https://raw.githubusercontent.com/chromium/chromium/refs/heads/main/services/network/public/cpp/permissions_policy/permissions_policy_features.json5"
    directives = set()
    response = httpx.get(source_url, timeout=HTTP_REQUEST_TIMEOUT_IN_SECONDS, follow_redirects=True)
    response.raise_for_status()
    data_json = json5.loads(response.text)
    for feature in data_json["data"]:
        directive_name = feature.get("permissions_policy_name").strip()
        directive = PermissionsPolicyDirective(directive_name, source=source_url, source_name="Chromium")
        directives.add(directive)
    return directives


def extract_directives_collection_from_source_mdn() -> set[PermissionsPolicyDirective]:
    source_url = "https://raw.githubusercontent.com/mdn/browser-compat-data/refs/heads/main/http/headers/Permissions-Policy.json"
    directives = set()
    response = httpx.get(source_url, timeout=HTTP_REQUEST_TIMEOUT_IN_SECONDS, follow_redirects=True)
    response.raise_for_status()
    data_json = response.json()["http"]["headers"]["Permissions-Policy"]
    for key in data_json:
        if key != "__compat":
            support_info = []
            directive_name = key
            directive_status = data_json[key]["__compat"]["status"]
            if directive_status["experimental"]:
                support_info.append("experimental")
            if directive_status["deprecated"]:
                support_info.append("deprecated")
            directive = PermissionsPolicyDirective(directive_name, support_level=",".join(support_info), source=source_url, source_name="MDN")
            directives.add(directive)
    return directives


def extract_directives_collection_from_source_w3c() -> set[PermissionsPolicyDirective]:
    source_url = "https://raw.githubusercontent.com/w3c/webappsec-permissions-policy/refs/heads/main/features.md"
    sections_regex = {
        "standardized": r'##\s*Standardized\s*Features(.*?)##',
        "proposed": r'##\s*Proposed\s*Features(.*?)##',
        "experimental": r'##\s*Experimental\s*Features(.*?)##',
        "retired": r'##\s*Retired\s*Features(.*?)##'
    }
    directives = set()
    response = httpx.get(source_url, timeout=HTTP_REQUEST_TIMEOUT_IN_SECONDS, follow_redirects=True)
    response.raise_for_status()
    md_content = response.text
    for section_name, section_regex in sections_regex.items():
        section_content = re.findall(section_regex, md_content, re.DOTALL | re.IGNORECASE)[0]
        directive_names = re.findall(r'|\s*`([a-z0-9\-]+)`\s*', section_content)
        for directive_name in directive_names:
            directive = PermissionsPolicyDirective(directive_name, support_level=section_name, source=source_url, source_name="W3C")
            directives.add(directive)
    return directives

##############################################
# Utilities functions to get OS information
##############################################


def get_os_info():
    system = platform.system()
    if system == "Windows":
        release = platform.release()
        # Windows 11 starts at build 22000; older Pythons report it as 10
        if release == "10" and sys.getwindowsversion().build >= 22000:
            release = "11"
        return f"Windows {release}"
    elif system == "Linux":
        try:
            info = platform.freedesktop_os_release()  # Python 3.10+
            return f"{info.get('NAME', 'Linux')} {info.get('VERSION_ID', '')}".strip()
        except (AttributeError, OSError):
            return f"Linux {platform.release()}"
    elif system == "Darwin":
        return f"macOS {platform.mac_ver()[0]}"
    return f"{system} {platform.release()}"

##########################################
# Utilities functions to test directives
##########################################


def make_permissions_policy_handler():
    class PermissionsPolicyHandler(BaseHTTPRequestHandler):
        def do_GET(self):
            params = parse_qs(urlparse(self.path).query)
            directive = params.get("directive")
            self.send_response(200 if directive is not None and len(directive) > 0 else 500)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(TEST_HTML_CONTENT)))
            if directive is not None and len(directive) > 0:
                self.send_header("Permissions-Policy", f"{directive[0]}={DENY_ALLOWLISTS_EXPRESSION}")
            self.end_headers()
            self.wfile.write(TEST_HTML_CONTENT)

        def log_message(self, format, *args):
            ts = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
            user_agent = self.headers.get("User-Agent", "<missing> <missing>")
            user_agent = user_agent.split(" ")[-2:]
            msg = format % args
            print(f"[{ts}][{' '.join(user_agent)}] {msg}")

    return PermissionsPolicyHandler


def start_local_server():
    server = ThreadingHTTPServer(("127.0.0.1", 0), make_permissions_policy_handler(),)
    host, port = server.server_address
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server, f"http://{host}:{port}"


def is_unsupported_directive_entry(entry: dict, directive_name: str | None) -> bool:
    text = (entry.get("text") or "").strip()
    if not text or not any(p.search(text) for p in UNSUPPORTED_PATTERNS):
        return False
    lower_text = text.lower()
    if directive_name and ("unrecognized feature" in lower_text or "unknown feature" in lower_text):
        return directive_name in lower_text
    return True


def test_directive(playwright, browser_name: str, url: str, directive_name: str) -> dict:
    launcher = getattr(playwright, browser_name)
    entries: list[dict] = []
    # Firefox never logs unknown Permissions-Policy directives to the console, so expose
    # document.featurePolicy (hidden behind a pref) to get the list of directives it knows
    launch_args = {"firefox_user_prefs": FIREFOX_USER_PREFS} if browser_name == "firefox" else {}
    browser = launcher.launch(headless=True, **launch_args)
    browser_version = browser.version
    context = browser.new_context()
    page = context.new_page()
    adapter = ChromiumCdpAdapter(entries) if browser_name == "chromium" else DiagnosticAdapter()
    adapter.attach(context, page)

    page.on(
        "console",
        lambda msg: entries.append({
            "source": "playwright.console",
            "level": msg.type,
            "text": msg.text,
            "location": msg.location,
        })
        if msg.type in ("error", "warning")
        else None,
    )

    page.goto(url, wait_until="load")
    page.wait_for_timeout(500)
    known_by_engine = None
    if browser_name == "firefox":
        known_by_engine = page.evaluate("(d) => { const p = document.permissionsPolicy || document.featurePolicy; return p ? p.features().includes(d) : null; }", directive_name)
    adapter.detach()
    browser.close()

    seen = set()
    unsupported_findings = []
    for entry in entries:
        key = (entry.get("level"), entry.get("text"))
        if key in seen:
            continue
        seen.add(key)
        if is_unsupported_directive_entry(entry, directive_name):
            unsupported_findings.append(entry)

    return {
        "browser_name": browser_name,
        "browser_version": browser_version,
        "directive": directive_name,
        "supported": len(unsupported_findings) == 0 and known_by_engine is not False,
        "unsupported_findings": unsupported_findings,
    }


if __name__ == "__main__":
    current_git_commit_hash = "NotSpecified"
    if len(sys.argv) == 2:
        current_git_commit_hash = sys.argv[1].strip()
    results = []
    test_browsers_count = len(TEST_BROWSERS)
    print("[+] Extract directives from sources.")
    # Extract all directive names using the order of sources that provide the most detailed information about the support
    # Ensure that all directive have a name and they are valid directives
    directives = extract_directives_collection_from_source_w3c() | extract_directives_collection_from_source_mdn() | extract_directives_collection_from_source_chromium()
    directives = {d for d in directives if d.key and d.key not in DIRECTIVES_TO_SKIP_BECAUSE_ARE_INVALID_NAMES}
    directives_count = len(directives)
    print(f"{directives_count} directives extracted.")
    # Start the local web server to test directives
    server, base_url = start_local_server()
    test_url_template = f"{base_url}/?directive=%s"
    print("[+] Local test web server started.")
    # Test directives
    print(f"[+] Test directives against browsers {"/".join(TEST_BROWSERS)}...")
    analysis_remarks = []
    try:
        with sync_playwright() as p:
            for browser_name in TEST_BROWSERS:
                # Test gathered directives
                for directive in directives:
                    url = test_url_template % quote(directive.key, safe='')
                    test_result = test_directive(p, browser_name, url, directive.key)
                    browser_identifier = f"{test_result["browser_name"]}_{test_result["browser_version"]}"
                    directive.browsers_support[browser_identifier] = test_result["supported"]
                    directive.browsers_test_results[browser_identifier] = test_result
                # Test a special dummy directive that do not exist in order to detect when a browser reply YES to support for non existing ones
                directive_canary = PermissionsPolicyDirective(DIRECTIVE_CANARY_TO_DETECT_FALSE_POSITIVE_SUPPORT)
                url = test_url_template % quote(directive_canary.key, safe='')
                test_result = test_directive(p, browser_name, url, directive_canary.key)
                print(f"Test result on '{browser_name}' for the dummary directive '{DIRECTIVE_CANARY_TO_DETECT_FALSE_POSITIVE_SUPPORT}': {test_result["supported"]}.")
                if test_result["supported"]:
                    analysis_remarks.append(f"{test_result["browser_name"].capitalize()} {test_result["browser_version"]} indicate support for non existing directive (tested with '{DIRECTIVE_CANARY_TO_DETECT_FALSE_POSITIVE_SUPPORT}') so results for this browser seems not accurate.")
    finally:
        server.shutdown()
        server.server_close()
        print("[+] Local test web server stopped.")
    print("[+] Check that results are present for each tested browser...")
    result_count = 0
    for directive in directives:
        result_count += len(directive.browsers_support)
    if result_count != (test_browsers_count * directives_count):
        raise Exception(f"Results are NOT present for each tested browser ==> (result_count:{result_count}) != (directives_count:{directives_count} * test_browsers_count:{test_browsers_count}).")  # noqa: TRY002
    else:
        print(f"OK, there are {result_count} test results for a total of {directives_count} directives against {test_browsers_count} browsers.")
    print("[+] Save analysis data...")
    ordered_directives = sorted(directives, key=lambda d: d.key)
    global_analysis_data = {
        "last_verification_date_utc": EXECUTION_DATETIME_UTC,
        "playwright_version": version("playwright"),
        "current_git_commit_hash": current_git_commit_hash,
        "analysis_operating_system": get_os_info(),
        "analysis_remarks": analysis_remarks,
        "analysis_data": [asdict(d) for d in ordered_directives],
        "permissions_policy_header_values": {}
    }
    # Generate the different value for the header "Permissions-Policy" using directives supports
    header_values = {"directives_supported_by_all_tested_browsers": [], "all_directives_whatever_the_support": []}
    for directive in ordered_directives:
        directive_expr = f"{directive.key}={DENY_ALLOWLISTS_EXPRESSION}"
        header_values["all_directives_whatever_the_support"].append(directive_expr)
        if directive.is_supported_by_all_browsers:
            header_values["directives_supported_by_all_tested_browsers"].append(directive_expr)
        for browser_identifier, is_directive_supported in directive.browsers_support.items():
            if is_directive_supported:
                # Keep only the browser name for the dict of header values
                browser_name = browser_identifier.split("_")[0]
                new_browser_identifier = f"{browser_name}_directives_supported_only"
                header_values.setdefault(new_browser_identifier, []).append(directive_expr)
    for header_value_identifier, header_value_directives in header_values.items():
        global_analysis_data["permissions_policy_header_values"][header_value_identifier] = ", ".join(header_value_directives)
    with open(ANALYSIS_DATA_FILE, "w", encoding=DEFAULT_ENCODING) as f:
        json.dump(global_analysis_data, f, indent=2)
    print(f"Saved to file '{ANALYSIS_DATA_FILE}'.")
