from abc import ABC, abstractmethod


class BaseDataset(ABC):
    @abstractmethod
    def load(self) -> list[str]:
        """Return a list of English text chunks ready to benchmark."""
        ...
