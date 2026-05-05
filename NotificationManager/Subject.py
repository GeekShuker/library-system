from abc import ABC
from typing import List
from NotificationManager import Observer

class Subject(ABC):
    """
    Interface (or base class) for a Subject that can be observed.
    """
    def __init__(self):
        self.observers: List[Observer] = []

    def attach(self, observer: Observer):
        """Register an observer if not already registered."""
        if observer not in self.observers:
            self.observers.append(observer)

    def detach(self, observer: Observer):
        """
        Deregister an observer.
        """
        if observer in self.observers:
            self.observers.remove(observer)

    def notify(self, observer: Observer,message: str):
        """
        Notify all observers about an event or state change.
        """
        observer.update(self, message)
