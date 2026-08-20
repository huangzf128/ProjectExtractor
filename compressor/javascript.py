import re
import p2ai_config
from .base import BaseCompressor
from common.path_utils import matches_any_pattern

# Matches a string/template literal OR a comment, in one pass.
# When a string is matched, group(1) is kept as-is; when a comment is
# matched, group(2) is discarded. This avoids blindly stripping "//" that
# happens to appear inside a string literal, e.g. const url = "http://foo",
# which the old two-step regex approach would have corrupted.
_STRING_OR_COMMENT_RE = re.compile(
    r'(`(?:[^`\\]|\\.)*`|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')|(//.*|/\*[\s\S]*?\*/)'
)

# Header patterns immediately followed by a function body's opening '{'.
# Covers: function declarations/expressions, class/object method shorthand
# (with a negative lookahead to exclude control-flow keywords like if/for/
# while/switch/catch, which also have "keyword (...) {" shape), and arrow
# functions (both with parenthesized params and a single bare param).
_FUNC_HEADER_RE = re.compile(
    r'(?:'
    r'function\s*\*?\s*\w*\s*\([^()]*\)'
    r'|\b(?!if\b|for\b|while\b|switch\b|catch\b|with\b|function\b|else\b|do\b|try\b|finally\b)\w+\s*\([^()]*\)'
    r'|\([^()]*\)\s*=>'
    r'|\b\w+\s*=>'
    r')\s*\{'
)

# ----- Safe symbol spacing: never touch inside strings/templates -----
# Group 1: string/template literal (keep as-is)
# Group 2: surrounding whitespace + symbol (we keep only the symbol)
_SAFE_SYMBOL_SPACE_RE = re.compile(
    r'(`(?:[^`\\]|\\.)*`|"(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')'
    r'|(\s*([,:=+*/{}();\-])\s*)'
)

def _safe_strip_symbol_spacing(code: str) -> str:
    """
    Remove whitespace around punctuation symbols (,:={}();+-*/) but preserve
    such whitespace when it appears inside string or template literals.
    """
    def repl(m):
        if m.group(1):          # matched a string/template literal → keep unchanged
            return m.group(1)
        elif m.group(2):        # matched whitespace + symbol → keep only the symbol
            return m.group(3)
        return m.group(0)       # fallback (should not occur)
    return _SAFE_SYMBOL_SPACE_RE.sub(repl, code)

def _find_matching_brace(code: str, open_idx: int) -> int:
    """
    Given the index of an opening '{', walks forward and returns the index
    of its matching '}', skipping over any braces that appear inside
    string/template literals. Returns -1 if no match is found (e.g. the
    snippet is malformed or truncated).
    """
    depth = 0
    i = open_idx
    n = len(code)
    in_str = None
    while i < n:
        ch = code[i]
        if in_str:
            if ch == '\\':
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch in ('"', "'", '`'):
            in_str = ch
            i += 1
            continue
        if ch == '{':
            depth += 1
        elif ch == '}':
            depth -= 1
            if depth == 0:
                return i
        i += 1
    return -1

def _skeletonize_js(code: str) -> str:
    """
    The "skeleton" technique for level 3 / aggressive JS-TS compression:
    finds function-like bodies (function declarations/expressions, class or
    object methods, arrow functions) and replaces their body content with
    '...', keeping only the signature so an AI can see the shape/relations
    of the code without the implementation details. Nested functions inside
    a body are naturally collapsed along with their enclosing body.

    This is a heuristic, regex + brace-matching approach since there is no
    real JS/TS parser available on the Python side, so exotic syntax (e.g.
    default parameter values containing nested parens) may not be
    recognized and will be left untouched.
    """
    result = []
    i = 0
    n = len(code)
    while i < n:
        m = _FUNC_HEADER_RE.search(code, i)
        if not m:
            result.append(code[i:])
            break
        header_end = m.end()
        brace_pos = header_end - 1
        close_pos = _find_matching_brace(code, brace_pos)
        if close_pos == -1:
            result.append(code[i:])
            break
        result.append(code[i:header_end])
        if close_pos == brace_pos + 1:
            # Empty body, e.g. function foo() {} - nothing to skeletonize.
            result.append('}')
        else:
            result.append('...}')
        i = close_pos + 1
    return ''.join(result)

class JavaScriptCompressor(BaseCompressor):
    """
    Highly optimized compressor strategy for JavaScript, TypeScript, JSX, and TSX.
    """

    def lossless(self, code: str, file_path: str = "") -> str:
        # Since JS/TS does not rely on indentation blocks, we can aggressively trim left indentations
        lines = [line.strip() for line in code.splitlines()]
        # Filter out empty lines to make it completely compact
        return "\n".join([line for line in lines if line])

    def lossy(self, code: str, file_path: str = "") -> str:

        # Anti-ReDoS Guard: Skip resource-heavy regex processing for minified files to prevent engine lockup
        if any(len(line) > 1000 for line in code.splitlines()):
            return self.lossless(code)

        # Inherit from lossless formatting first
        code = self.lossless(code)

        # Read configurations (Default to True if not configured)
        remove_comments = getattr(p2ai_config, 'REMOVE_COMMENTS', True)
        strip_getter_setter = getattr(p2ai_config, 'STRIP_GETTER_SETTER', True)

        # Remove comments optionally
        if remove_comments:
            # Strip comments in a single string/comment-aware pass so that
            # "//" or "/*" occurring inside a string or template literal
            # (e.g. a URL like "http://foo") is never mistaken for the
            # start of a comment and stripped out.
            code = _STRING_OR_COMMENT_RE.sub(lambda m: m.group(1) if m.group(1) else '', code)

        # Strip basic getters and setters optionally
        if strip_getter_setter:
            # Matches: get prop() { return this._prop; }
            code = re.sub(r'get\s+(\w+)\s*\(\s*\)\s*{\s*return\s+this\._\1;?\s*}', '', code)
            # Matches: set prop(val) { this._prop = val; }
            code = re.sub(r'set\s+(\w+)\s*\(\s*(\w+)\s*\)\s*{\s*this\._\1\s*=\s*\2;?\s*}', '', code)

        # Shorten bracket statements for simple guard returns
        # e.g., if (x) { return y; } -> if(x)return y;
        # Uses re.DOTALL because real-world code typically has the
        # condition, return, and closing brace on separate lines; without
        # it, "." never matches the newlines between them and this
        # shorthand almost never fires.
        code = re.sub(r'if\s*\((.*?)\)\s*\{\s*return\s+(.*?);?\s*\}', r'if(\1)return \2;', code, flags=re.DOTALL)

        # Absolutely safe symbol spacing removal (No configuration required)
        # Removes spaces around operators and symbols: , : = { } ( ) + - * / ;
        code = _safe_strip_symbol_spacing(code)

        # Clean up any residual empty lines created by removing comments/getters
        lines = [line.strip() for line in code.splitlines()]
        return "\n".join([line for line in lines if line])

    def aggressive(self, code: str, file_path: str = "") -> str:

        # Anti-ReDoS Guard: Fall back to lossless if minified characteristics are observed
        if any(len(line) > 1000 for line in code.splitlines()):
            return self.lossless(code)

        # Level 3 always starts from the lossy result.
        code = self.lossy(code, file_path)

        # SKELETON_ONLY_PATHS decides, for THIS specific file, whether the
        # "skeleton" technique (strip function bodies down to signatures)
        # is applied. It never changes which mode is used (that's decided
        # once, globally, by COMPRESSION_MODE) - it only toggles this one
        # technique within aggressive mode. If this file isn't a skeleton
        # target, no other aggressive-only technique has been decided yet
        # for JS/TS, so the lossy result above is returned as-is.
        skeleton_paths = getattr(p2ai_config, 'SKELETON_ONLY_PATHS', [])
        if not matches_any_pattern(file_path, skeleton_paths):
            return code

        code = _skeletonize_js(code)
        lines = [line.strip() for line in code.splitlines()]
        return "\n".join([line for line in lines if line])
