#!/bin/bash

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
NC='\033[0m'

# Check if a directory is provided as an argument
if [ $# -lt 1 ]; then
  echo -e "${RED}ERROR${NC}: Please provide a directory to check."
  exit 1
fi

TARGET_DIR="$1"

# Verify the provided directory exists
if [ ! -d "$TARGET_DIR" ]; then
  echo -e "${RED}ERROR${NC}: The provided directory does not exist."
  exit 1
fi

# Find all files matching the pattern
all_files=$(find "$TARGET_DIR" -type f \( -name "*.cpp" -o -name "*.c" -o -name "*.h" -o -name "*.hpp" -o -name "*.cc" -o -name "*.cxx" -o -name "*.py" -o -name "*.sh" -o -name "*.bash" -o -name "*.html" -o -name "*.htm" \) ! -path "$TARGET_DIR/.git/*" ! -path "$TARGET_DIR/build/*" ! -path "$TARGET_DIR/third_party/*")

# echo $all_files

echo "Checking comment language for all project files..."
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
file_list=$(echo "$all_files" | tr '\n' ' ')
python3 ${SCRIPT_DIR}/check_comment_language.py $file_list
status=$?
if [ $status -ne 0 ]; then
  echo -e "${RED}ERROR${NC}: Chinese comments detected in project files. Please use English comments only."
  exit 1
fi
echo -e "${GREEN}Success: All comment language checks passed${NC}"
