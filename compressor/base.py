from abc import ABC, abstractmethod

class BaseCompressor(ABC):
    """
    Abstract base class for all language-specific compressors.
    Forces child classes to implement three tiers of compression.
    """

    @abstractmethod
    def lossless(self, code: str) -> str:
        """
        Tier 1: Lossless compression.
        Safely strips whitespaces and empty lines depending on language specification.
        """
        pass

    @abstractmethod
    def lossy(self, code: str, file_path: str = "") -> str:
        """
        Tier 2: Language-specific lossy compression.
        Removes syntax noise, boilerplate structures, and non-essential comments.
        """
        pass

    @abstractmethod
    def aggressive(self, code: str, file_path: str = "") -> str:
        """
        Tier 3: Aggressive lossy compression.
        Strips implementation blocks, simplifies long variables, and aims for maximum token reduction.
        """
        pass

    def compress(self, code: str, mode: int, file_path: str = "") -> str:
        """
        Unified router entrypoint to dispatch based on compression mode level.
        :param code: Cleaned source code from generic preprocessor.
        :param mode: Compression level (1: Lossless, 2: Lossy, 3: Aggressive).
        :return: Compressed source code.
        """
        if mode == 1:
            return self.lossless(code, file_path)
        elif mode == 2:
            return self.lossy(code, file_path)
        elif mode == 3:
            return self.aggressive(code, file_path)
        return code
