from AUDIT.logger import log
import heapq
import time

class Event:
    """Generic Event Object"""
    def __init__(self, name, data=None, sender=None):
        self.name = name
        self.data = data or {}
        self.sender = sender
        self.timestamp = time.time()

class EventBus:
    """
    Publish/Subscribe Event System
    - Decouples features
    - Supports priority listeners
    """
    _subscribers = {} # {event_name: [(priority, callback), ...]}
    
    @classmethod
    def subscribe(cls, event_name, callback, priority=0):
        """
        Subscribe to an event
        priority: Higher number = earlier execution
        """
        if event_name not in cls._subscribers:
            cls._subscribers[event_name] = []
            
        # Add and sort by priority (descending)
        cls._subscribers[event_name].append((priority, callback))
        cls._subscribers[event_name].sort(key=lambda x: x[0], reverse=True)
        
        log(f"Subscribed to '{event_name}' with priority {priority}", 'DEBUG', 'EVENT')

    @classmethod
    def unsubscribe(cls, event_name, callback):
        """Unsubscribe from an event"""
        if event_name in cls._subscribers:
            cls._subscribers[event_name] = [
                (p, c) for p, c in cls._subscribers[event_name] if c != callback
            ]

    @classmethod
    def publish(cls, event_name, data=None, sender=None):
        """
        Publish an event to all subscribers
        """
        if event_name not in cls._subscribers:
            return
            
        event = Event(event_name, data, sender)
        log(f"Publishing '{event_name}' from {sender}", 'DEBUG', 'EVENT')
        
        for priority, callback in cls._subscribers[event_name]:
            try:
                callback(event)
            except Exception as e:
                log(f"Error in event listener for '{event_name}': {e}", 'ERROR', 'EVENT')
