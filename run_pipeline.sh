#!/bin/bash

echo "----------------------------------------"
echo " Smart Office Image Processing (macOS) "
echo "----------------------------------------"

# Check if Python is available
if ! command -v python3 &> /dev/null
then
    echo "Python 3.9+ is not installed. Please install it from https://www.python.org/"
    exit 1
fi

# Install required packages
echo "Installing Python packages..."
pip3 install --upgrade pip
pip3 install opencv-python numpy pandas scipy tqdm networkx ultralytics ipython

# Validate main script
if [ ! -f "process_images.py" ]; then
    echo "Error: process_images.py not found."
    exit 1
fi

# Check raw_images folder
if [ ! -d "raw_images" ]; then
    echo "Error: raw_images folder not found."
    exit 1
fi

# Check for supported images
IMAGE_COUNT=$(find raw_images -type f \( -iname "*.jpg" -o -iname "*.jpeg" -o -iname "*.png" \) | wc -l)

if [ "$IMAGE_COUNT" -eq 0 ]; then
    echo "No supported image files found in raw_images."
    exit 1
fi

# Create output folder if needed
mkdir -p output

# Run the script
echo "Running process_images.py..."
python3 process_images.py

echo "Processing complete. Check the output folder."
