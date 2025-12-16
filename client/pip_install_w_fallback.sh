#!/bin/bash

while IFS= read -r line; do
    # Skip empty lines and comments
    [[ -z "$line" || "$line" =~ ^# ]] && continue

    pkg="$line"
    echo "Installing $pkg..."

    if pip install "$pkg"; then
        echo "Installed: $pkg"
    else
        echo "Version not compatible. Installing latest compatible version..."
        pip install "$(echo $pkg | cut -d'=' -f1)"
    fi

done < requirements.txt