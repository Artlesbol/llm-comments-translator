# Chinese Comment Translator

This tool automatically translates Chinese comments in code files to English using AI API.

## Setup

1. Copy the example configuration file:
```bash
cp config.example.json config.json
```

2. Edit `config.json` and add your real API token:
```json
{
  "api_config": {
    "url": "https://api.siliconflow.cn/v1/chat/completions",
    "model": "Qwen/QwQ-32B",
    "token": "your_real_api_token_here"
  },
  "translation_config": {
    "max_retries": 3,
    "timeout": 30,
    "temperature": 0.1
  }
}
```

3. Install required Python packages:
```bash
pip3 install requests
```

## Usage

### Quick Start (Recommended)
Use the automated script that combines checking and translation:
```bash
# Make the script executable (first time only)
chmod +x auto_translate.sh

# Run on the entire project
./auto_translate.sh .

# Run on a specific directory
./auto_translate.sh tools/chiprunner
```

### Manual Usage

#### Method 1: Pipe check.sh output directly
```bash
./hooks/check.sh /path/to/project | python3 translate_comments.py --stdin
```

#### Method 2: Save check.sh output to file first
```bash
./hooks/check.sh /path/to/project > check_output.txt
python3 translate_comments.py --input check_output.txt
```

#### Method 3: Use with custom config file
```bash
./hooks/check.sh /path/to/project | python3 translate_comments.py --stdin --config my_config.json
```

## Example Workflow

1. **Check for Chinese comments:**
```bash
./hooks/check.sh tools/chiprunner
```

2. **If Chinese comments are found, the output will look like:**
```
ERROR: Chinese comments found in /Users/artlesbol/Work/tpu-mlir/tools/chiprunner/atomic_exec_bm1688.cpp
  Line 461: 动态分配内存
  Line 466: 动态分配内存
  Line 468: 动态分配内存
  Line 471: 处理内存分配失败
  Line 483: 释放动态分配的内存
```

3. **Translate automatically:**
```bash
./auto_translate.sh tools/chiprunner
```

The tool will:
1. Parse the output to identify files and line numbers with Chinese comments
2. Read each file and locate the Chinese comments
3. Translate each comment using the AI API (e.g., "动态分配内存" → "Allocate memory dynamically")
4. Replace the Chinese comments with English translations while preserving code formatting
5. Save the updated files
6. Re-run the check to verify all comments were translated

## Features

- **Smart comment detection**: Supports multiple comment styles (C/C++, Python, Shell, HTML)
- **Format preservation**: Maintains original indentation and comment formatting
- **Error handling**: Includes retry logic and graceful error handling
- **Batch processing**: Can handle multiple files with multiple comments each
- **Verification**: Automatically re-checks after translation to ensure success

## Supported Comment Formats

- C/C++ style: `// comment` and `/* comment */`
- Python/Shell style: `# comment`
- HTML style: `<!-- comment -->`

## Git Configuration

The `config.json` file has been added to `.gitignore` to keep your API token secure. Only the `config.example.json` template is committed to the repository.

## Files Created

- `config.example.json` - Template configuration (committed to git)
- `config.json` - Your actual configuration with API token (ignored by git)
- `translate_comments.py` - Main translation script
- `auto_translate.sh` - Automated checking and translation script
- `TRANSLATE_COMMENTS_README.md` - This documentation

## Technical Details

The translation prompt is specifically designed for code comments:
> "You are a professional technical translator. Please translate the following Chinese code comment to English. Keep it concise, technically accurate, and maintain the style of code comments."

This ensures translations are:
- Technically accurate
- Appropriately concise for code comments
- Professional in tone
- Contextually appropriate for software development