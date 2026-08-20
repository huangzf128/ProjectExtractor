from .base import BaseCompressor

class ConfigCompressor(BaseCompressor):
    """
    Compressor for configuration files (.json, .xml, .yaml, etc.)
    Only lossless compression is implemented; lossy and aggressive fall back to lossless.
    """
    def lossless(self, code: str, file_path: str = "") -> str:
        """
        Lossless compression: remove redundant vertical whitespace and trailing spaces.
        """
        lines = code.splitlines()
        compressed_lines = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                continue
            # Keep left indentation but strip trailing spaces
            compressed_lines.append(line.rstrip())
        return "\n".join(compressed_lines)

    def lossy(self, code: str, file_path: str = "") -> str:
        """Lossy compression: currently same as lossless for config files."""
        return self.lossless(code, file_path)

    def aggressive(self, code: str, file_path: str = "") -> str:
        """Aggressive compression: currently same as lossless for config files."""
        return self.lossless(code, file_path)
