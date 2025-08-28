#!/usr/bin/env python3
"""
Chinese Comment Translator
Parses check.sh output to find Chinese comments and translates them to English using AI API.
"""

import json
import re
import sys
import requests
import argparse
from pathlib import Path
from typing import Dict, List, Tuple
import time


class CommentTranslator:
    def __init__(self, config_path: str = "config.json"):
        """Initialize translator with configuration."""
        self.config = self._load_config(config_path)
        self.api_config = self.config["api_config"]
        self.translation_config = self.config["translation_config"]

    def _load_config(self, config_path: str) -> Dict:
        """Load configuration from JSON file."""
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: Configuration file '{config_path}' not found.")
            print("Please copy config.example.json to config.json and update with your API token.")
            sys.exit(1)

    def parse_check_output(self, check_output: str) -> Dict[str, List[Tuple[int, str]]]:
        """Parse check.sh output to extract Chinese comments by file."""
        errors = {}
        current_file = None

        # Remove ANSI color codes from the output
        ansi_escape = re.compile(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])')
        clean_output = ansi_escape.sub('', check_output)

        lines = clean_output.strip().split('\n')
        for line in lines:
            line = line.strip()

            # Match ERROR line with file path
            error_match = re.match(r'ERROR: Chinese comments found in (.+)', line)
            if error_match:
                current_file = error_match.group(1)
                errors[current_file] = []
                continue

            # Match line number and comment
            line_match = re.match(r'Line (\d+): (.+)', line)
            if line_match and current_file:
                line_num = int(line_match.group(1))
                comment = line_match.group(2).strip()
                errors[current_file].append((line_num, comment))

        return errors

    def translate_comment(self, chinese_comment: str) -> str:
        """Translate a single Chinese comment to English using AI API."""
        prompt = f"""You are a professional technical translator. Please translate the following Chinese code comment to English.
        If the comment is a single line of code, keep it as is.
Keep it concise, technically accurate, and maintain the style of code comments.
Only return the translated comment without any additional explanation.

Chinese comment: {chinese_comment}"""

        payload = {
            "model": self.api_config["model"],
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": self.translation_config["temperature"]
        }

        headers = {
            "Authorization": f"Bearer {self.api_config['token']}",
            "Content-Type": "application/json"
        }

        for attempt in range(self.translation_config["max_retries"]):
            try:
                response = requests.post(
                    self.api_config["url"],
                    json=payload,
                    headers=headers,
                    timeout=self.translation_config["timeout"]
                )
                response.raise_for_status()

                result = response.json()
                translated = result["choices"][0]["message"]["content"].strip()

                # # Remove any <think> tags and their content
                # think_pattern = r'<think>.*?</think>'
                # translated = re.sub(think_pattern, '', translated, flags=re.DOTALL).strip()

                # Clean up the response (remove quotes if present)
                if translated.startswith('"') and translated.endswith('"'):
                    translated = translated[1:-1]

                return translated

            except Exception as e:
                print(f"Translation attempt {attempt + 1} failed: {e}")
                if attempt < self.translation_config["max_retries"] - 1:
                    time.sleep(2 ** attempt)  # Exponential backoff
                else:
                    print(f"\033[91mFailed to translate: {chinese_comment}\033[0m")
                    return f"{chinese_comment}"

    def process_file(self, file_path: str, comments_to_translate: List[Tuple[int, str]]) -> str:
        """Process a single file and replace Chinese comments with English translations."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
        except Exception as e:
            print(f"Error reading file {file_path}: {e}")
            return ""

        # Sort by line number in descending order to avoid line number shifts
        comments_to_translate.sort(key=lambda x: x[0], reverse=True)

        for line_num, chinese_comment in comments_to_translate:
            if 1 <= line_num <= len(lines):
                original_line = lines[line_num - 1]  # Convert to 0-based index

                print(f"Translating line {line_num}: \033[93m{chinese_comment}\033[0m")
                english_comment = self.translate_comment(chinese_comment)
                print(f"Translation: \033[92m{english_comment}\033[0m")

                # More sophisticated comment replacement
                updated_line = self._replace_comment_in_line(original_line, chinese_comment, english_comment)
                lines[line_num - 1] = updated_line

        return ''.join(lines)

    def _replace_comment_in_line(self, line: str, chinese_comment: str, english_comment: str) -> str:
        """Replace Chinese comment with English translation while preserving formatting."""
        # Handle different comment styles

        # C/C++ style comments: // comment
        if '//' in line:
            # Find the position of //
            comment_start = line.find('//')
            if comment_start != -1:
                prefix = line[:comment_start + 2]
                suffix = line[line.find(chinese_comment) + len(chinese_comment):]
                # Preserve spacing after //
                if prefix.endswith('// '):
                    return prefix + english_comment + suffix
                else:
                    return prefix + ' ' + english_comment + suffix

        # C style comments: /* comment */
        elif '/*' in line and '*/' in line:
            start_pos = line.find('/*')
            end_pos = line.find('*/', start_pos) + 2
            prefix = line[:start_pos + 2]
            suffix = line[end_pos - 2:]
            # Preserve spacing
            if prefix.endswith('/* ') and suffix.startswith(' */'):
                return prefix + english_comment + suffix
            elif prefix.endswith('/*') and suffix.startswith('*/'):
                return prefix + ' ' + english_comment + ' ' + suffix
            else:
                return prefix + english_comment + suffix

        # Python/Shell style comments: # comment
        elif '#' in line:
            comment_start = line.find('#')
            if comment_start != -1:
                prefix = line[:comment_start + 1]
                suffix = line[line.find(chinese_comment) + len(chinese_comment):]
                # Preserve spacing after #
                if prefix.endswith('# '):
                    return prefix + english_comment + suffix
                else:
                    return prefix + ' ' + english_comment + suffix

        # HTML style comments: <!-- comment -->
        elif '<!--' in line and '-->' in line:
            start_pos = line.find('<!--')
            end_pos = line.find('-->', start_pos) + 3
            prefix = line[:start_pos + 4]
            suffix = line[end_pos - 3:]
            # Preserve spacing
            if prefix.endswith('<!-- ') and suffix.startswith(' -->'):
                return prefix + english_comment + suffix
            else:
                return prefix + ' ' + english_comment + ' ' + suffix

        # Fallback: simple replacement
        else:
            return line.replace(chinese_comment, english_comment)

    def run(self, check_output: str):
        """Main execution function."""
        print("Parsing check.sh output...")
        errors = self.parse_check_output(check_output)

        if not errors:
            print("No Chinese comments found in the output.")
            return

        print(f"Found Chinese comments in {len(errors)} files.")

        for file_path, comments in errors.items():
            print(f"\nProcessing file: {file_path}")
            print(f"Found {len(comments)} Chinese comments to translate.")

            updated_content = self.process_file(file_path, comments)

            if updated_content:
                # Write the updated content back to the file
                try:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        f.write(updated_content)
                    print(f"Successfully updated {file_path}")
                except Exception as e:
                    print(f"Error writing to file {file_path}: {e}")
            else:
                print(f"Skipped updating {file_path} due to errors.")


def main():
    parser = argparse.ArgumentParser(description="Translate Chinese comments to English")
    parser.add_argument("--config", default="config.json", help="Configuration file path")
    parser.add_argument("--input", help="Input file containing check.sh output")
    parser.add_argument("--stdin", action="store_true", help="Read check.sh output from stdin")

    args = parser.parse_args()

    # Read check.sh output
    if args.input:
        with open(args.input, 'r', encoding='utf-8') as f:
            check_output = f.read()
    elif args.stdin:
        check_output = sys.stdin.read()
    else:
        print("Please provide input via --input file or --stdin")
        sys.exit(1)

    translator = CommentTranslator(args.config)
    translator.run(check_output)


if __name__ == "__main__":
    main()
