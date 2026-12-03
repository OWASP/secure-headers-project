#!/bin/bash
#########################################################################
# Generate the PNG image files from corresponding MMD (mermaid) files.
#
# Dependencies:
#   https://github.com/mermaid-js/mermaid-cli
#
# Reference:
#   https://github.com/mermaid-js/mermaid-cli/blob/master/.github/workflows/test.yml#L24
#   https://mermaid.js.org/config/theming.html
#########################################################################
# Constants
PUPPETEER_CONFIG=$(mktemp --suffix=.json)
MERMAID_CONFIG_FILE_LOCATION="$(pwd)/stats_mermaid_config.json"
IMAGE_FOLDER_LOCATION="../mainsite/assets/tab_stats_generated_images"
echo '{"args":["--no-sandbox","--disable-setuid-sandbox"]}' > "$PUPPETEER_CONFIG"
echo "[i] MERMAID_CONFIG_FILE_LOCATION => $MERMAID_CONFIG_FILE_LOCATION"
file $MERMAID_CONFIG_FILE_LOCATION
# Generate images
# We use aa-exec since Ubuntu 24.04's AppArmor profile blocks the use of puppeteer otherwise
# See https://github.com/puppeteer/puppeteer/issues/12818
cd $IMAGE_FOLDER_LOCATION
for mmd_file in *.mmd
do
    png_file="${mmd_file%%.*}.png"
    #aa-exec --profile=chrome npx -p @mermaid-js/mermaid-cli mmdc --quiet --input "$mmd_file" --output "$png_file" --outputFormat png --configFile "$MERMAID_CONFIG_FILE_LOCATION" --puppeteerConfigFile "$PUPPETEER_CONFIG"
    npx -p @mermaid-js/mermaid-cli mmdc --quiet --input "$mmd_file" --output "$png_file" --outputFormat png --configFile "$MERMAID_CONFIG_FILE_LOCATION" --puppeteerConfigFile "$PUPPETEER_CONFIG"
done
# Only let PNG files
rm *.mmd
rm "$PUPPETEER_CONFIG"
cd -
