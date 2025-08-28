#!/bin/bash

# Translate Chinese Comments Script
# This script runs check.sh and automatically translates any found Chinese comments

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m'

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Check if config.json exists
if [ ! -f "$SCRIPT_DIR/config.json" ]; then
    echo -e "${RED}ERROR${NC}: config.json not found."
    echo "Please copy config.example.json to config.json and add your API token:"
    echo "  cp config.example.json config.json"
    echo "  # Edit config.json and add your real API token"
    exit 1
fi

# Check if a directory is provided as an argument
if [ $# -lt 1 ]; then
    echo -e "${RED}ERROR${NC}: Please provide a directory to check."
    echo "Usage: $0 <target_directory>"
    exit 1
fi

TARGET_DIR="$1"

# Verify the provided directory exists
if [ ! -d "$TARGET_DIR" ]; then
    echo -e "${RED}ERROR${NC}: The provided directory does not exist."
    exit 1
fi

echo "Checking for Chinese comments in: $TARGET_DIR"

# Run check.sh and capture output
CHECK_OUTPUT=$(bash "$SCRIPT_DIR/hooks/check.sh" "$TARGET_DIR" 2>&1)
CHECK_STATUS=$?

if [ $CHECK_STATUS -eq 0 ]; then
    echo -e "${GREEN}Success: No Chinese comments found${NC}"
    exit 0
fi

# Chinese comments found, check if they are actually in the expected format
if echo "$CHECK_OUTPUT" | grep -q "ERROR: Chinese comments found"; then
    echo -e "${YELLOW}Chinese comments detected. Starting translation...${NC}"
    echo ""
    
    # Run translation
    echo "$CHECK_OUTPUT" | python3 "$SCRIPT_DIR/translate_comments.py" --stdin
    TRANSLATE_STATUS=$?
    
    if [ $TRANSLATE_STATUS -eq 0 ]; then
        echo ""
        echo -e "${GREEN}Translation completed successfully!${NC}"
        echo "Re-running check to verify..."
        
        # Re-run check to see if all comments were translated
        bash "$SCRIPT_DIR/hooks/check.sh" "$TARGET_DIR"
        FINAL_STATUS=$?
        
        if [ $FINAL_STATUS -eq 0 ]; then
            echo -e "${GREEN}All Chinese comments have been successfully translated!${NC}"
        else
            echo -e "${YELLOW}Some Chinese comments may still remain. Please check manually.${NC}"
        fi
    else
        echo -e "${RED}Translation failed. Please check the error messages above.${NC}"
        exit 1
    fi
else
    # Some other error from check.sh
    echo -e "${RED}Check failed with error:${NC}"
    echo "$CHECK_OUTPUT"
    exit 1
fi