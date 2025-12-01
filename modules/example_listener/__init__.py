"""
Example Listener Feature

This example demonstrates:
- Declaring dependencies on other features
- Using EventBus to subscribe to events
- Using call_feature for inter-feature communication
- Proper documentation and comments

**Feature: framework-improvements**
**Validates: Requirements 3.1, 3.3, 3.4, 3.5**
"""

from __future__ import annotations
from typing import Any, ClassVar

# Import the base class for all features
from FEATURE.feature_base import FeatureBase

# Import EventBus for subscribing to events
from SYSTEM.advanced_services.event_system import EventBus, Event


class Feature(FeatureBase):
    """
    Example Listener Feature
    
    A feature that listens to events from example_counter and demonstrates:
    - Dependency declaration
    - Event subscription (pub/sub pattern)
    - Inter-feature communication via call_feature
    """
    
    # =========================================================================
    # REQUIRED METADATA
    # =========================================================================
    
    FEATURE_ID: ClassVar[str] = "example_listener"
    FEATURE_NAME: ClassVar[str] = "Example Listener"
    FEATURE_VERSION: ClassVar[str] = "1.0.0"
    
    # =========================================================================
    # DEPENDENCIES
    # This feature depends on example_counter
    # The framework will ensure example_counter is loaded first
    # =========================================================================
    
    DEPENDENCIES: ClassVar[list[str]] = ["example_counter"]
    
    # =========================================================================
    # INTERNAL STATE
    # =========================================================================
    
    _event_log: ClassVar[list[dict[str, Any]]] = []
    _is_enabled: ClassVar[bool] = False
    
    # =========================================================================
    # LIFECYCLE HOOKS
    # =========================================================================
    
    @classmethod
    def on_validate(cls) -> bool:
        """
        Validate that this feature can be loaded.
        
        Since we depend on example_counter, the framework will check
        that dependency automatically. We can add additional checks here.
        """
        cls.log("Validating example_listener feature...", 'DEBUG')
        return True
    
    @classmethod
    def on_register(cls) -> None:
        """
        Register the feature and subscribe to events.
        
        This demonstrates:
        - Subscribing to events from other features
        - Using call_feature to interact with dependencies
        """
        cls.log("Registering example_listener feature", 'INFO')
        cls._event_log = []
        cls._is_enabled = True
        
        # Subscribe to events from example_counter
        # The EventBus allows loose coupling between features
        EventBus.subscribe("counter_changed", cls._on_counter_changed, priority=10)
        EventBus.subscribe("counter_reset", cls._on_counter_reset, priority=10)
        
        # Example: Call the counter feature to get initial value
        # This demonstrates inter-feature communication
        initial_count = cls.call_feature("example_counter", "get_count")
        cls.log(f"Initial counter value: {initial_count}", 'INFO')
    
    @classmethod
    def on_unregister(cls) -> None:
        """
        Unregister the feature and unsubscribe from events.
        
        Important: Always unsubscribe from events to prevent memory leaks
        and errors when the feature is unloaded.
        """
        cls.log("Unregistering example_listener feature", 'INFO')
        cls._is_enabled = False
        
        # Unsubscribe from events
        EventBus.unsubscribe("counter_changed", cls._on_counter_changed)
        EventBus.unsubscribe("counter_reset", cls._on_counter_reset)
    
    @classmethod
    def on_enable(cls) -> None:
        """Re-subscribe to events when enabled."""
        cls.log("Enabling example_listener feature", 'INFO')
        cls._is_enabled = True
        
        # Re-subscribe to events
        EventBus.subscribe("counter_changed", cls._on_counter_changed, priority=10)
        EventBus.subscribe("counter_reset", cls._on_counter_reset, priority=10)
    
    @classmethod
    def on_disable(cls) -> None:
        """Unsubscribe from events when disabled."""
        cls.log("Disabling example_listener feature", 'INFO')
        cls._is_enabled = False
        
        # Unsubscribe from events
        EventBus.unsubscribe("counter_changed", cls._on_counter_changed)
        EventBus.unsubscribe("counter_reset", cls._on_counter_reset)
    
    # =========================================================================
    # PUBLIC API
    # =========================================================================
    
    @classmethod
    def get_api(cls) -> dict[str, Any]:
        """
        Expose methods for other features to call.
        """
        return {
            "get_event_log": cls.get_event_log,
            "clear_event_log": cls.clear_event_log,
            "get_event_count": cls.get_event_count,
            "trigger_counter_increment": cls.trigger_counter_increment,
        }
    
    # =========================================================================
    # EVENT HANDLERS
    # These methods are called when events are published
    # =========================================================================
    
    @classmethod
    def _on_counter_changed(cls, event: Event) -> None:
        """
        Handle counter_changed events.
        
        Args:
            event: The Event object containing:
                - name: "counter_changed"
                - data: {"value": int, "change": int}
                - sender: "example_counter"
                - timestamp: float
        """
        if not cls._is_enabled:
            return
        
        value = event.data.get("value", 0)
        change = event.data.get("change", 0)
        
        cls.log(f"Counter changed: {value} (change: {change:+d})", 'DEBUG')
        
        # Log the event
        cls._event_log.append({
            "type": "counter_changed",
            "value": value,
            "change": change,
            "timestamp": event.timestamp
        })
    
    @classmethod
    def _on_counter_reset(cls, event: Event) -> None:
        """
        Handle counter_reset events.
        
        Args:
            event: The Event object containing:
                - name: "counter_reset"
                - data: {"old_value": int, "new_value": int}
                - sender: "example_counter"
                - timestamp: float
        """
        if not cls._is_enabled:
            return
        
        old_value = event.data.get("old_value", 0)
        
        cls.log(f"Counter was reset from {old_value}", 'INFO')
        
        # Log the event
        cls._event_log.append({
            "type": "counter_reset",
            "old_value": old_value,
            "timestamp": event.timestamp
        })
    
    # =========================================================================
    # FEATURE METHODS
    # =========================================================================
    
    @classmethod
    def get_event_log(cls) -> list[dict[str, Any]]:
        """
        Get the log of all received events.
        
        Returns:
            List of event dictionaries
        """
        return cls._event_log.copy()
    
    @classmethod
    def clear_event_log(cls) -> None:
        """Clear the event log."""
        cls._event_log.clear()
        cls.log("Event log cleared", 'DEBUG')
    
    @classmethod
    def get_event_count(cls) -> int:
        """
        Get the number of events received.
        
        Returns:
            Number of events in the log
        """
        return len(cls._event_log)
    
    @classmethod
    def trigger_counter_increment(cls, amount: int = 1) -> int:
        """
        Trigger an increment on the counter feature.
        
        This demonstrates using call_feature to interact with other features.
        
        Args:
            amount: Amount to increment by
            
        Returns:
            New counter value
        """
        cls.log(f"Triggering counter increment by {amount}", 'DEBUG')
        
        # Use call_feature to call the counter's increment method
        # This is the recommended way to interact with other features
        result = cls.call_feature("example_counter", "increment", amount)
        
        return result
