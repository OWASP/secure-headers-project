#!/bin/bash
# sudo apt-get install -y libatomic1
# pip install --no-cache-dir -r requirements.txt
playwright install --with-deps chromium firefox
python analyzer.py