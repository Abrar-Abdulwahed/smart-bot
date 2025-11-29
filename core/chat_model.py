from abc import ABC, abstractmethod


class ChatModel(ABC):
    @abstractmethod
    def chat(self, message: str, image_path = None):
        pass

    @abstractmethod
    def clear(self):
        pass

    @property
    @abstractmethod
    def history(self):
        pass
