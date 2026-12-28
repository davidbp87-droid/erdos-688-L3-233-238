#!/bin/sh
# Verification only (stdlib python3). Run from this directory.
set -e
cd "$(dirname "$0")"
python3 verify.py certs/n233_q5.json
python3 verify2.py certs/n233_q5.json
python3 verify2.py --witnesses witnesses.json
python3 negative_controls.py certs/n233_q5.json witnesses.json
echo "RUN.SH ALL PASS"
