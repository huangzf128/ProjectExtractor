import p2ai_config
from .generic import generic_preprocess
from .javascript import JavaScriptCompressor
from .python import PythonCompressor
from .java import JavaCompressor
from .config_file import ConfigCompressor

# Central Registry mapping file extensions to their tactical strategy instances
STRATEGY_REGISTRY = {
    '.ts': JavaScriptCompressor(),
    '.tsx': JavaScriptCompressor(),
    '.js': JavaScriptCompressor(),
    '.jsx': JavaScriptCompressor(),
    '.py': PythonCompressor(),
    '.java': JavaCompressor(),
    '.json': ConfigCompressor(),
    '.xml': ConfigCompressor(),
    '.yaml': ConfigCompressor(),
    '.yml': ConfigCompressor(),
    '.toml': ConfigCompressor(),
    '.config': ConfigCompressor(),
}

def compress_code(code: str, file_extension: str, file_path: str = "") -> str:
    """
    The main high-level API for Project2AI codebase processing.

    Args:
        code (str): The raw text contents of the source file.
        file_extension (str): File extension with dot (e.g., '.tsx').
    """
    # 1. Apply globally safe preprocessing
    clean_code = generic_preprocess(code)

    # 2. Extract compression level from global configuration (1, 2, or 3)
    mode = getattr(p2ai_config, 'COMPRESSION_MODE', 1)

    # 3. Route to specific language compressor strategy
    strategy = STRATEGY_REGISTRY.get(file_extension.lower())
    if strategy:
        return strategy.compress(clean_code, mode, file_path)

    # Fallback to generic clean code if no specific language parser is defined
    return clean_code
