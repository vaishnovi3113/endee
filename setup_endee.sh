#!/bin/bash
set -e

echo ">>> Cloning Endee Repository..."
if [ ! -d "endee_src" ]; then
    git clone https://github.com/EndeeLabs/endee.git endee_src
else
    echo "Endee source already exists. Pulling latest..."
    cd endee_src && git pull && cd ..
fi

echo ">>> Building Endee (Release Mode, Neon Optimization for Apple Silicon)..."
cd endee_src
chmod +x install.sh

# Assuming user is on Mac Apple Silicon as detected earlier (arm64)
# If Linux, it would be --avx2 or --avx512 depending on CPU
# We hardcode for the user's current environment as per requirement
./install.sh --release --neon

echo ">>> Build Complete!"
echo "To start the server, run:"
echo "cd endee_src"
echo "NDD_DATA_DIR=../endee_data ./build/ndd-neon"
