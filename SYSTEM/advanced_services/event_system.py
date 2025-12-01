"""
Publish/Subscribe Event System.
Decouples features with priority-based listeners.
Thread-safe implementation using RLock.
"""

from __future__ import annotations
import threading
import time
from typing import Any, Callable, ClassVar, Optional

from AUDIT.logger import log


class Event:
    """
    Generic Event Object.
    
    Attributes:
        name: The event name
        data: Event payload data
        sender: The sender identifier
        timestamp: When the event was created
    """
    
    def __init__(
        self, 
        name: str, 
        data: Optional[dict[str, Any]] = None, 
        sender: Optional[str] = None
    ) -> None:
        self.name: str = name
        self.data: dict[str, Any] = data or {}
        self.sender: Optional[str] = sender
        self.timestamp: float = time.time()


# Type alias for event callbacks
EventCallback = Callable[[Event], None]


class EventBus:
    """
    Publish/Subscribe Event System
    - Decouples features
    - Supports priority listeners
    - Thread-safe operations
    """
    
    _subscribers: ClassVar[dict[str, list[tuple[int, EventCallback]]]] = {}
    _lock: ClassVar[threading.RLock] = threading.RLock()
    
    @classmethod
    def subscribe(
        cls, 
        event_name: str, 
        callback: EventCallback, 
        priority: int = 0
    ) -> None:
        """
        Subscribe to an event.
        
        Args:
            event_name: The name of the event to subscribe to
            callback: Function to call when event is published
            priority: Higher number = earlier execution (default 0)
        """
        with cls._lock:
            if event_name not in cls._subscribers:
                cls._subscribers[event_name] = []
                
            # Add and sort by priority (descending)
            cls._subscribers[event_name].append((priority, callback))
            cls._subscribers[event_name].sort(key=lambda x: x[0], reverse=True)
            
        log(f"Subscribed to '{event_name}' with priority {priority}", 'DEBUG', 'EVENT')

    @classmethod
    def unsubscribe(cls, event_name: str, callback: EventCallback) -> None:
        """
        Unsubscribe from an event.
        
        Args:
            event_name: The name of the event
            callback: The callback to remove
        """
        with cls._lock:
            if event_name in cls._subscribers:
                cls._subscribers[event_name] = [
                    (p, c) for p, c in cls._subscribers[event_name] if c != callback
                ]

    @classmethod
    def publish(
        cls, 
        event_name: str, 
        data: Optional[dict[str, Any]] = None, 
        sender: Optional[str] = None
    ) -> None:
        """
        Publish an event to all subscribers.
        
        Args:
            event_name: The name of the event
            data: Event payload data
            sender: Identifier of the sender
        """
        # Get subscribers while holding lock
        with cls._lock:
            if event_name not in cls._subscribers:
                return
            subscribers = list(cls._subscribers[event_name])
        
        # Create event and notify subscribers outside lock
        event = Event(event_name, data, sender)
        log(f"Publishing '{event_name}' from {sender}", 'DEBUG', 'EVENT')
        
        for priority, callback in subscribers:
            try:
                callback(event)
            except Exception as e:
                log(f"Error in event listener for '{event_name}': {e}", 'ERROR', 'EVENT')
    
    @classmethod
    def clear(cls) -> None:
        """Clear all subscribers. Useful for testing."""
        with cls._lock:
            cls._subscribers.clear()
    
    @classmethod
    def get_subscriber_count(cls, event_name: str) -> int:
        """
        Get the number of subscribers for an event.
        
        Args:
            event_name: The name of the event
            
        Returns:
            Number of subscribers
        """
        with cls._lock:
            return len(cls._subscribers.get(event_name, []))
