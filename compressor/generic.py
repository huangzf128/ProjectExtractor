import re
import p2ai_config

def generic_preprocess(code: str) -> str:
    """
    Globally safe preprocessor applicable to any text/code file.
    No syntax rules are broken here.
    """
    if not code:
        return ""

    # 1. Clean UTF-8 BOM if present
    code = code.lstrip('\ufeff')

    # 2. Trim trailing whitespaces from each line
    lines = [line.rstrip() for line in code.splitlines()]
    code = "\n".join(lines)

    # 3. Collapse multiple empty lines (3 or more consecutive newlines) to a single newline
    code = re.sub('\\n{3,}', '\n\n', code)

    # Check global configuration for SVG stripping
    compress_svg = getattr(p2ai_config, 'COMPRESS_SVG', True)

    if compress_svg:

        # Global Inline SVG Minimization (Highly beneficial for web and app repos)
        # Replaces complex inline <svg>...</svg> blocks with a simple placeholder token
        code = re.sub('<svg[\\s\\S]*?</svg>', '<svg>[SVG_ICON_OMITTED]</svg>', code, flags=re.IGNORECASE)

        # Also strip ultra-long path data values inside partial SVG wrappers or custom formats
        code = re.sub('d="M[0-9a-zA-Z\\s\\-\\.,]{50,}"', 'd="[SVG_PATH_OMITTED]"', code)

    return code
