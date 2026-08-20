import os
import fnmatch

def matches_any_pattern(path: str, patterns: list) -> bool:
    """
    Check if a given path (relative, Unix-style) matches any pattern in the list.
    Patterns can be:
        - Exact file/directory name
        - Directory prefix (e.g., 'src' matches 'src/main.py')
        - Wildcard patterns (e.g., '*.py', 'src/**/*.js')
    If patterns is empty, returns True (include all).
    """
    if not patterns:
        return True

    # Normalize path to use forward slashes
    norm_path = path.replace('\\', '/').lstrip('/')
    for pattern in patterns:
        norm_pattern = pattern.replace('\\', '/').strip('/')
        if not norm_pattern:
            continue
        # Exact match
        if norm_path == norm_pattern:
            return True
        # Directory prefix: path starts with pattern + '/'
        if norm_path.startswith(norm_pattern + '/'):
            return True
        # Wildcard match (fnmatch handles *, ?, [seq])
        if fnmatch.fnmatch(norm_path, norm_pattern):
            return True
    return False
