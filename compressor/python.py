import ast
import re
import p2ai_config
from .base import BaseCompressor
from common.path_utils import matches_any_pattern

class PythonDocstringStripper(ast.NodeTransformer):
    """
    AST Transformer to safely strip docstrings from modules and classes.
    It ensures that if stripping a docstring leaves a body empty, a 'pass'
    statement is added to preserve syntactic correctness.
    """
    def _strip_docstring(self, body):
        if not body:
            return body
        first = body[0]
        is_docstring = False

        # Check if the first node of the block is a string expression (docstring)
        if isinstance(first, ast.Expr):
            if isinstance(first.value, ast.Constant) and isinstance(first.value.value, str):
                is_docstring = True
            elif hasattr(ast, 'Str') and isinstance(first.value, ast.Str):
                is_docstring = True

        if is_docstring:
            new_body = body[1:]
            # If removing the docstring leaves the body completely empty, insert 'pass'
            if not new_body:
                return [ast.Pass()]
            return new_body
        return body

    def visit_Module(self, node):
        self.generic_visit(node)
        node.body = self._strip_docstring(node.body)
        return node

    def visit_ClassDef(self, node):
        self.generic_visit(node)
        node.body = self._strip_docstring(node.body)
        return node

    def visit_FunctionDef(self, node):
        self.generic_visit(node)
        node.body = self._strip_docstring(node.body)
        return node

    def visit_AsyncFunctionDef(self, node):
        self.generic_visit(node)
        node.body = self._strip_docstring(node.body)
        return node

class PythonSkeletonTransformer(ast.NodeTransformer):
    """
    AST Transformer that replaces the body of functions and async functions
    with a placeholder (...) to create a skeleton of the code.
    """
    def visit_FunctionDef(self, node):
        # Replace the function body with an Ellipsis (...) constant
        node.body = [ast.Expr(value=ast.Constant(value=Ellipsis))]
        return node

    def visit_AsyncFunctionDef(self, node):
        # Replace the async function body with an Ellipsis (...) constant
        node.body = [ast.Expr(value=ast.Constant(value=Ellipsis))]
        return node


class PythonCompressor(BaseCompressor):
    """
    Compressor implementation for Python files, supporting three levels:
    1. Lossless (remove empty lines and whitespace)
    2. Lossy (remove comments and docstrings)
    3. Aggressive (replace function bodies with ellipsis using AST)
    """
    def lossless(self, code: str, file_path: str = "") -> str:
        """
        Performs lossless compression by stripping empty lines.
        """
        lines = code.splitlines()
        return "\n".join([line for line in lines if line.strip()])

    def lossy(self, code: str, file_path: str = "") -> str:
        """
        Performs lossy compression by stripping comments and docstrings.
        Uses AST transformation for perfect correctness, and falls back to
        a safe regex parser if AST parsing fails (e.g. on syntax errors).
        """
        # Read the configuration setting
        remove_comments = getattr(p2ai_config, 'REMOVE_COMMENTS', False)
        if remove_comments:
            try:
                # AST parsing automatically discards all `#` inline comments safely
                tree = ast.parse(code)
                stripper = PythonDocstringStripper()
                clean_tree = stripper.visit(tree)
                # Reconstruct source code without comments/docstrings
                clean_code = ast.unparse(clean_tree)
                return self.lossless(clean_code)
            except Exception:
                # Fallback to robust regex if AST parsing fails
                return self._lossy_regex_fallback(code)

        return self.lossless(code)

    def _lossy_regex_fallback(self, code: str) -> str:
        """
        Safe regex fallback that strips comments and triple-quoted strings.
        Unlike naive regex, this avoids stripping '#' characters inside active string literals,
        preventing unterminated string literal errors when parsing code.
        """
        # Match either string literals (group 1) OR actual comments (group 2)
        pattern = re.compile(
            r'("""[\s\S]*?"""|'
            r"'''[\s\S]*?'''|"
            r'"(?:[^"\\]|\\.)*"|'
            r"'(?:[^'\\]|\\.)*'"
            r')|(#.*)'
        )
        # If group 2 (comment) is matched, replace with empty; otherwise keep the string literal intact
        clean_code = pattern.sub(lambda m: m.group(1) if m.group(1) else '', code)
        return self.lossless(clean_code)

    def aggressive(self, code: str, file_path: str = "") -> str:
        """
        Performs aggressive compression by parsing code into an AST,
        stripping docstrings, and replacing all function bodies with ellipsis.
        Fallback to lossy mode if AST parsing fails.
        """
        skeleton_paths = getattr(p2ai_config, 'SKELETON_ONLY_PATHS', [])
        if not matches_any_pattern(file_path, skeleton_paths):
            # Skeleton (strip function bodies) is off for this file. No other
            # aggressive-mode technique has been decided yet for Python, so
            # fall back to lossy-level compression for now.
            return self.lossy(code, file_path)

        try:
            # Parse code into an Abstract Syntax Tree (AST)
            tree = ast.parse(code)

            # 1. First strip module-level and class-level docstrings
            stripper = PythonDocstringStripper()
            tree = stripper.visit(tree)

            # 2. Traverse and replace function/async function bodies with Ellipsis (...)
            transformer = PythonSkeletonTransformer()
            tree = transformer.visit(tree)

            # 3. Convert modified AST back to source code (automatically strips all `#` comments)
            skeleton_code = ast.unparse(tree)
            return self.lossless(skeleton_code)
        except Exception as e:
            # Fallback to lossy compression in case of any syntax errors or issues
            print(f"[Warning] Failed to apply aggressive compression to {file_path or 'unknown'}: {e}")
            return self.lossy(code, file_path)
