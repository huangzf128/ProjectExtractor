import re
import p2ai_config
from .base import BaseCompressor
from common.path_utils import matches_any_pattern
from .javascript import _find_matching_brace

# Matches Java string/char literals (group 1, kept) or // and /* */ comments
# (group 2, stripped). Does not special-case Java 15+ text blocks ("""..."""),
# which is a known limitation of this heuristic approach.
_STRING_OR_COMMENT_RE = re.compile(
    r'("(?:[^"\\]|\\.)*"|\'(?:[^\'\\]|\\.)*\')'
    r'|(//.*|/\*[\s\S]*?\*/)'
)

# Matches trivial getters: [modifiers] Type getFoo() { return this.foo; }
# (also covers boolean isFoo()). The backreference \1, combined with
# IGNORECASE, tolerates the usual getFoo()/foo camelCase mismatch.
_GETTER_RE = re.compile(
    r'(?:public|protected|private)\s+(?:static\s+)?[\w<>\[\],.\s]+?\s+'
    r'(?:get|is)(\w+)\s*\(\s*\)\s*\{\s*return\s+(?:this\.)?\1\s*;?\s*\}',
    re.IGNORECASE
)

# Matches trivial setters: [modifiers] void setFoo(Type foo) { this.foo = foo; }
_SETTER_RE = re.compile(
    r'(?:public|protected|private)\s+(?:static\s+)?void\s+'
    r'set(\w+)\s*\(\s*[\w<>\[\],.\s]+\s+(\w+)\s*\)\s*\{\s*this\.\1\s*=\s*\2\s*;?\s*\}',
    re.IGNORECASE
)

# Keywords that can precede '(' but are NOT a method/constructor signature.
_JAVA_NOT_METHOD_KEYWORDS = (
    r'if|for|while|switch|catch|else|do|try|finally|synchronized|'
    r'return|new|throw|instanceof'
)

# Heuristic method/constructor header: optional modifiers, optional generic
# type params, optional return type, name, parameter list, optional throws
# clause, ending in '{'. Deliberately excludes control-flow keywords so
# if/for/while/etc. blocks are left untouched.
_FUNC_HEADER_RE = re.compile(
    r'(?:(?:public|private|protected|static|final|abstract|synchronized|'
    r'native|transient|strictfp|default)\s+)*'
    r'(?:<[\w\s,?&extends]*>\s*)?'
    r'(?:[\w\[\]<>.,]+\s+)*?'
    r'\b(?!(?:' + _JAVA_NOT_METHOD_KEYWORDS + r')\b)\w+\s*\([^()]*\)\s*'
    r'(?:throws\s+[\w.,\s]+)?\s*'
    r'\{'
)


def _skeletonize_java(code: str) -> str:
    """
    The "skeleton" technique for level 3 / aggressive Java compression:
    finds method and constructor signatures and replaces their body content
    with '...', keeping only the signature so an AI can see the shape of
    the code without the implementation details. Class/interface/enum
    bodies themselves are left untouched (they have no parameter list, so
    they never match the header pattern), meaning methods nested inside
    them are still found and skeletonized individually.
    This is a heuristic, regex + brace-matching approach since there is no
    real Java parser available on the Python side, so unusual signatures
    (e.g. annotations with parenthesized arguments directly touching the
    method name, multi-line generic bounds) may not be recognized and will
    be left untouched.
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
            result.append('}')
        else:
            result.append('...}')
        i = close_pos + 1
    return ''.join(result)


class JavaCompressor(BaseCompressor):
    def lossless(self, code: str, file_path: str = '') -> str:
        """
        Tier 1: Safely strips blank lines and leading/trailing whitespace
        on every line. Does not touch code semantics.
        """
        lines = [line.strip() for line in code.splitlines()]
        return '\n'.join([line for line in lines if line])

    def lossy(self, code: str, file_path: str = '') -> str:
        """
        Tier 2: Removes comments and (optionally) trivial getter/setter
        methods, gated by p2ai_config.REMOVE_COMMENTS and
        p2ai_config.STRIP_GETTER_SETTER respectively.
        """
        code = self.lossless(code)
        remove_comments = getattr(p2ai_config, 'REMOVE_COMMENTS', False)
        strip_getter_setter = getattr(p2ai_config, 'STRIP_GETTER_SETTER', True)
        if remove_comments:
            code = _STRING_OR_COMMENT_RE.sub(
                lambda m: m.group(1) if m.group(1) else '', code
            )
        if strip_getter_setter:
            code = _GETTER_RE.sub('', code)
            code = _SETTER_RE.sub('', code)
        lines = [line.strip() for line in code.splitlines()]
        return '\n'.join([line for line in lines if line])

    def aggressive(self, code: str, file_path: str = '') -> str:
        """
        Tier 3: Applies lossy compression, then (if this file is a
        skeleton target per p2ai_config.SKELETON_ONLY_PATHS) collapses
        method/constructor bodies down to '...', leaving only signatures.
        """
        code = self.lossy(code, file_path)
        skeleton_paths = getattr(p2ai_config, 'SKELETON_ONLY_PATHS', [])
        if not matches_any_pattern(file_path, skeleton_paths):
            return code
        code = _skeletonize_java(code)
        lines = [line.strip() for line in code.splitlines()]
        return '\n'.join([line for line in lines if line])
