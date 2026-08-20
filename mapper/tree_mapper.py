import os
import fnmatch

def should_ignore(name, ignore_patterns):
    """
    Check if a file or directory name/path matches the ignore patterns (supports wildcards).
    """
    for pattern in ignore_patterns:
        if fnmatch.fnmatch(name, pattern):
            return True
    return False

def generate_project_map(root_dir, ignore_patterns, indent=""):
    """
    Recursively traverse the directory to generate the tree structure and collect valid file paths.
    """
    tree_str = ""
    valid_files = []

    try:
        items = sorted(os.listdir(root_dir))
    except PermissionError:
        return "", []

    # Filter out items that match the ignore patterns
    filtered_items = [item for item in items if not should_ignore(item, ignore_patterns)]

    for i, item in enumerate(filtered_items):
        path = os.path.join(root_dir, item)
        is_last = (i == len(filtered_items) - 1)
        marker = "└── " if is_last else "├── "

        tree_str += f"{indent}{marker}{item}\n"

        if os.path.isdir(path):
            next_indent = indent + ("    " if is_last else "│   ")
            # Recursive call
            sub_tree, sub_files = generate_project_map(path, ignore_patterns, next_indent)
            tree_str += sub_tree
            valid_files.extend(sub_files)
        else:
            valid_files.append(path)

    return tree_str, valid_files

def run_mapper(target_dir, ignore_patterns):
    """
    The main interface function for the mapper module.
    """
    # Use the directory name as the root of the tree
    project_name = os.path.basename(os.path.abspath(target_dir))
    tree_content = f"{project_name}/\n"

    sub_tree, file_list = generate_project_map(target_dir, ignore_patterns)
    tree_content += sub_tree

    return tree_content, file_list
