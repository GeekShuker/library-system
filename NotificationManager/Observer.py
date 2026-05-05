from abc import ABC, abstractmethod

class Observer(ABC):
    """
    Interface for observers that need to get updates from the Subject.
    """

    @abstractmethod
    def update(self, subject, message):
        """
        Will be called by the Subject's notify() method.
        """
        pass