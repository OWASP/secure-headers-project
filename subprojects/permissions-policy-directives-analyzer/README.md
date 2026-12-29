# OWASP Secure Headers Project permissions-policy directives analyzer

🎯 The objective is to identify **directives** of the http response header [Permissions-Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Permissions_Policy) supported by differents moderns browsers.

💡 The idea come from this [issue](https://github.com/OWASP/secure-headers-project/issues/327).

## Sources used

1. [W3C's policy-controlled feature registry](https://github.com/w3c/webappsec-permissions-policy/blob/main/features.md).
2. [MDN's browser-compat-data inventory](https://github.com/mdn/browser-compat-data/blob/main/http/headers/Permissions-Policy.json)
3. [Chromium's Permissions Policy inventory](https://github.com/chromium/chromium/blob/main/services/network/public/cpp/permissions_policy/permissions_policy_features.json5).

## Support information

📦 The file [analyze-data.json](analyze-data.json) contains the test results of the last run.

📊 This file is used by the **mainsite** to generate the report via this [script](../../ci/permissions_policy_directives_analyze_generate_dashboard.py) and [workflow](../../.github/workflows/mainsite_generate_permissions-policy-directives-analyze-dashboard.yml).

## Run the analyze

> 📍 Ensure to install the dependencies listed in file [requirements.txt](requirements.txt) and run the command `playwright install --with-deps chromium firefox` one time prior to run the script.

The script [analyzer.py](analyzer.py) perform the analyse and generate the `analyze-data.json` file mentioned above:

```bash
$ python analyzer.py
[+] Extract directives from sources.
117 directives extracted.
[+] Local test web server started.
[+] Test directives against browsers chromium/firefox...
...
Done.
[+] Save analysis data...
Saved to file 'analyze-data.json'.
```
