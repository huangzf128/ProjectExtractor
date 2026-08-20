import sys
import os
import p2ai_config

from mapper.tree_mapper import run_mapper
from compressor import compress_code
from packager.xml_packager import build_output

def main():
    """
    The elegant entry point for Project2AI.
    Handles CLI arguments, scans directories, routes compression, and outputs results.
    """
    # Parse and validate command-line arguments
    if len(sys.argv) < 2:
        print("Error: Missing target directory.")
        print("Usage: python main.py <target_directory>")
        sys.exit(1)

    target_dir = os.path.abspath(sys.argv[1])
    if not os.path.isdir(target_dir):
        print(f"Error: Target path '{target_dir}' is not a valid directory.")
        sys.exit(1)

    print(f"Starting Project2AI on target: {target_dir}")

    # Retrieve exclude patterns from global configuration
    ignore_patterns = getattr(p2ai_config, 'IGNORE_PATTERNS', [])

    # Step A: Generate clean directory tree structure map
    # Step B: Scan and collect all valid code files under the directory
    tree_str, file_list = run_mapper(target_dir, ignore_patterns)

    output_mode = getattr(p2ai_config, 'OUTPUT_MODE', 2)
    build_output(target_dir, tree_str, file_list, output_mode)

    print("Job completed successfully!")


if __name__ == "__main__":
    main()
