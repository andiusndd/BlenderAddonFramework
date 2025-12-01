"""
Example Counter Feature

This example demonstrates:
- All FeatureBase lifecycle hooks
- Exposing API via get_api()
- Publishing events via EventBus
- Proper documentation and comments

**Feature: framework-improvements**
**Validates: Requirements 3.1, 3.2, 3.3, 3.5**
"""

from __future__ import annotations
from typing import Any, ClassVar

# Import the base class for all features
from FEATURE.feature_base import FeatureBase

# Import EventBus for publishing events
from SYSTEM.advanced_services.event_system import EventBus


class Feature(FeatureBase):
    """
    Example Counter Feature
    
    A simple counter that demonstrates framework capabilities:
    - Lifecycle hooks (on_validate, on_register, on_unregister, on_enable, on_disable)
    - API exposure for inter-feature communication
    - Event publishing for loose coupling
    """
    
    # =========================================================================
    # REQUIRED METADATA
    # Every feature must define these class variables
    # =========================================================================
    
    FEATURE_ID: ClassVar[str] = "example_counter"
    FEATURE_NAME: ClassVar[str] = "Example Counter"
    FEATURE_VERSION: ClassVar[str] = "1.0.0"
    
    # =========================================================================
    # OPTIONAL: Dependencies
    # List feature IDs that must be loaded before this feature
    # =========================================================================
    
    DEPENDENCIES: ClassVar[list[str]] = []  # No dependencies for this example
    
    # =========================================================================
    # INTERNAL STATE
    # Feature-specific state variables
    # =========================================================================
    
    _counter: ClassVar[int] = 0
    _is_enabled: ClassVar[bool] = False
    
    # =========================================================================
    # LIFECYCLE HOOKS
    # These methods are called by the framework at specific points
    # =========================================================================
    
    @classmethod
    def on_validate(cls) -> bool:
        """
        Called before registration.
        
        Use this to check if the feature can be loaded:
        - Check for required dependencies (external libraries, etc.)
        - Validate environment conditions
        - Return False to skip this feature
        
        Returns:
            True if feature can be registered, False to skip
        """
        cls.log("Validating example_counter feature...", 'DEBUG')
        
        # Example: Check for optional dependency
        # try:
        #     import some_optional_lib
        # except ImportError:
        #     cls.log("Optional library not found, skipping feature", 'WARNING')
        #     return False
        
        return True
    
    @classmethod
    def on_register(cls) -> None:
        """
        Called when feature is registered.
        
        Use this to:
        - Register Blender classes (operators, panels, etc.)
        - Initialize resources
        - Set up initial state
        """
        cls.log("Registering example_counter feature", 'INFO')
        cls._counter = 0
        cls._is_enabled = True
        
        # Publish event to notify other features
        EventBus.publish(
            "feature_registered",
            data={"feature_id": cls.FEATURE_ID},
            sender=cls.FEATURE_ID
        )
    
    @classmethod
    def on_unregister(cls) -> None:
        """
        Called when feature is unregistered.
        
        Use this to:
        - Unregister Blender classes
        - Clean up resources
        - Save state if needed
        """
        cls.log("Unregistering example_counter feature", 'INFO')
        cls._is_enabled = False
        
        # Publish event to notify other features
        EventBus.publish(
            "feature_unregistered",
            data={"feature_id": cls.FEATURE_ID},
            sender=cls.FEATURE_ID
        )
    
    @classmethod
    def on_enable(cls) -> None:
        """
        Called when feature is enabled via feature flags.
        
        Use this to:
        - Resume operations
        - Show UI elements
        - Re-subscribe to events
        """
        cls.log("Enabling example_counter feature", 'INFO')
        cls._is_enabled = True
    
    @classmethod
    def on_disable(cls) -> None:
        """
        Called when feature is disabled via feature flags.
        
        Use this to:
        - Pause operations
        - Hide UI elements
        - Unsubscribe from events
        """
        cls.log("Disabling example_counter feature", 'INFO')
        cls._is_enabled = False
    
    # =========================================================================
    # PUBLIC API
    # Methods exposed to other features via get_api()
    # =========================================================================
    
    @classmethod
    def get_api(cls) -> dict[str, Any]:
        """
        Return dict of public methods for other features.
        
        Other features can call these methods using:
            FeatureBase.call_feature("example_counter", "increment")
            FeatureBase.call_feature("example_counter", "get_count")
        
        Returns:
            Dict mapping method names to callable methods
        """
        return {
            "increment": cls.increment,
            "decrement": cls.decrement,
            "get_count": cls.get_count,
            "reset": cls.reset,
            "is_enabled": cls.is_feature_enabled,
        }
    
    # =========================================================================
    # FEATURE METHODS
    # The actual functionality of this feature
    # =========================================================================
    
    @classmethod
    def increment(cls, amount: int = 1) -> int:
        """
        Increment the counter.
        
        Args:
            amount: Amount to increment by (default 1)
            
        Returns:
            New counter value
        """
        if not cls._is_enabled:
            cls.log("Cannot increment: feature is disabled", 'WARNING')
            return cls._counter
        
        cls._counter += amount
        cls.log(f"Counter incremented to {cls._counter}", 'DEBUG')
        
        # Publish event for listeners
        EventBus.publish(
            "counter_changed",
            data={"value": cls._counter, "change": amount},
            sender=cls.FEATURE_ID
        )
        
        return cls._counter
    
    @classmethod
    def decrement(cls, amount: int = 1) -> int:
        """
        Decrement the counter.
        
        Args:
            amount: Amount to decrement by (default 1)
            
        Returns:
            New counter value
        """
        if not cls._is_enabled:
            cls.log("Cannot decrement: feature is disabled", 'WARNING')
            return cls._counter
        
        cls._counter -= amount
        cls.log(f"Counter decremented to {cls._counter}", 'DEBUG')
        
        # Publish event for listeners
        EventBus.publish(
            "counter_changed",
            data={"value": cls._counter, "change": -amount},
            sender=cls.FEATURE_ID
        )
        
        return cls._counter
    
    @classmethod
    def get_count(cls) -> int:
        """
        Get the current counter value.
        
        Returns:
            Current counter value
        """
        return cls._counter
    
    @classmethod
    def reset(cls) -> int:
        """
        Reset the counter to zero.
        
        Returns:
            New counter value (0)
        """
        old_value = cls._counter
        cls._counter = 0
        cls.log(f"Counter reset from {old_value} to 0", 'INFO')
        
        # Publish event for listeners
        EventBus.publish(
            "counter_reset",
            data={"old_value": old_value, "new_value": 0},
            sender=cls.FEATURE_ID
        )
        
        return cls._counter
    
    @classmethod
    def is_feature_enabled(cls) -> bool:
        """
        Check if the feature is currently enabled.
        
        Returns:
            True if enabled, False otherwise
        """
        return cls._is_enabled
