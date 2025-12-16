#!/bin/bash

# Exit immediately on errors
set -e

sudo apt install -y python3-virtualenv tcpdump curl unzip zip

URL="https://zenodo.org/records/4757574/files/web_tracking_data.tar.gz?download=1"
DEST="evaluation/OUS/data/data.tar.gz"
EXTRACT_DIR="evaluation/OUS/data/"

curl -L "$URL" -o "$DEST"
tar -xzf "$DEST" -C "$EXTRACT_DIR"
rm -f "$DEST"

virtualenv venv
source venv/bin/activate
pip install -r requirements.txt

echo "Done! All prerequisites have been installed."
