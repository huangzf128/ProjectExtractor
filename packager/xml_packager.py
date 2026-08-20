# packager/xml_packager.py
import os
import fnmatch
import p2ai_config
from compressor import compress_code
from common.path_utils import matches_any_pattern

def read_file_with_encoding(file_path, preferred_encoding=None):
    """
    Read a file with the given preferred encoding, or attempt multiple fallbacks.
    Returns (content, used_encoding).
    """
    encodings_to_try = []
    if preferred_encoding:
        encodings_to_try.append(preferred_encoding)
    # Add common fallback encodings
    encodings_to_try.extend(['utf-8', 'ms932', 'shift_jis', 'euc-jp', 'gbk', 'gb2312', 'latin-1'])
    # Remove duplicates while preserving order
    seen = set()
    encodings_to_try = [enc for enc in encodings_to_try if not (enc in seen or seen.add(enc))]

    for enc in encodings_to_try:
        try:
            with open(file_path, 'r', encoding=enc, errors='strict') as f:
                content = f.read()
            return content, enc
        except (UnicodeDecodeError, LookupError):
            continue
    # If all fail, fallback to 'utf-8' with errors='ignore' (preserve original behavior)
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    return content, 'utf-8 (with ignore)'

def write_map_content(f, tree_str: str) -> str:
    """Writes the project map structure directly to the file stream."""
    f.write("<project_map>\n")
    f.write(tree_str.strip())
    f.write("\n</project_map>\n")

def write_source_content(f, target_dir: str, file_list: list):
    """Streams and compresses source code directly into the file stream to prevent memory bloating."""
    target_patterns = getattr(p2ai_config, 'TARGET_PATH', [])
    source_encoding = getattr(p2ai_config, 'SOURCE_ENCODING', None)

    f.write("<source_codes>\n")
    for file_path in file_list:
        relative_path = os.path.relpath(file_path, start=target_dir)
        if not matches_any_pattern(relative_path, target_patterns):
            continue

        ext = os.path.splitext(file_path)[1]
        try:
            content, enc = read_file_with_encoding(file_path, source_encoding)

            # Print a console warning if the encoding relies on the lossy fallback
            if enc == 'utf-8 (with ignore)':
                print(f"[Warning] File '{relative_path}' fell back to UTF-8 with errors ignored. Text might be corrupted.")

            compressed = compress_code(content, ext, file_path)

            f.write(f'  <file path="{relative_path}">\n')
            f.write(compressed)
            f.write('\n  </file>\n')
        except Exception as e:
            print(f"[Error] Failed to process file '{relative_path}': {e}")
            continue
    f.write("</source_codes>\n")

def build_output(target_dir: str, tree_str: str, file_list: list, output_mode: int):
    """
    Generates a single output file {project_name}.txt
    Uses a streaming approach to write data directly to the file, preventing memory explosion.
    """

    project_name = os.path.basename(os.path.abspath(target_dir))
    parent_dir = os.path.dirname(os.path.abspath(target_dir))
    output_path = os.path.join(parent_dir, f"{project_name}.txt")

    # Prepare the header
    header = "=== AI CONTEXT PACKAGE ===\nThe following data contains the project structure and/or compressed source code.\n"

    if output_mode not in (1, 2, 3):
        raise ValueError(f"Invalid OUTPUT_MODE: {output_mode}. Use 1, 2, or 3.")

    # Open the file and stream content directly to disk
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(header)

        if output_mode in (1, 3):
            write_map_content(f, tree_str)

        if output_mode == 3:
            f.write("\n")  # Blank line separator

        if output_mode in (2, 3):
            write_source_content(f, target_dir, file_list)

    print(f"[Packager] Output streaming completed. Written to: {output_path}")
    return output_path
