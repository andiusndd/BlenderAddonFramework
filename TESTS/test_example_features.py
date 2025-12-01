"""
Unit tests for Example Features.

Tests lifecycle hooks, inter-feature communication, and EventBus integration.

**Feature: framework-improvements**
**Validates: Requirements 3.2, 3.3, 3.4**
"""

import sys
import os
from pathlib import Path
from unittest.mock import MagicMock

# Setup path and mock bpy BEFORE any framework imports
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

if 'bpy' not in sys.modules:
    bpy_mock = MagicMock()
    bpy_mock.utils.user_resource.return_value = "/tmp/blender_test"
    sys.modules['bpy'] = bpy_mock

import pytest

from FEATURE.module_registry import ModuleRegistry
from SYSTEM.advanced_services.event_system import EventBus


class TestExampleCounterFeature:
    """Tests for example_counter feature."""
    
    def setup_method(self):
        """Reset state before each test."""
        ModuleRegistry.clear()
        EventBus.clear()
        
        # Import and reset the feature
        from modules.example_counter import Feature as CounterFeature
        CounterFeature._counter = 0
        CounterFeature._is_enabled = False
        self.CounterFeature = CounterFeature
    
    def test_on_validate_returns_true(self):
        """Test that on_validate returns True."""
        assert self.CounterFeature.on_validate() is True
    
    def test_on_register_initializes_state(self):
        """Test that on_register initializes the counter."""
        self.CounterFeature.on_register()
        
        assert self.CounterFeature._counter == 0
        assert self.CounterFeature._is_enabled is True
    
    def test_on_unregister_disables_feature(self):
        """Test that on_unregister disables the feature."""
        self.CounterFeature.on_register()
        self.CounterFeature.on_unregister()
        
        assert self.CounterFeature._is_enabled is False
    
    def test_on_enable_enables_feature(self):
        """Test that on_enable enables the feature."""
        self.CounterFeature._is_enabled = False
        self.CounterFeature.on_enable()
        
        assert self.CounterFeature._is_enabled is True
    
    def test_on_disable_disables_feature(self):
        """Test that on_disable disables the feature."""
        self.CounterFeature._is_enabled = True
        self.CounterFeature.on_disable()
        
        assert self.CounterFeature._is_enabled is False
    
    def test_get_api_returns_methods(self):
        """Test that get_api returns the expected methods."""
        api = self.CounterFeature.get_api()
        
        assert "increment" in api
        assert "decrement" in api
        assert "get_count" in api
        assert "reset" in api
        assert "is_enabled" in api
    
    def test_increment_increases_counter(self):
        """Test that increment increases the counter."""
        self.CounterFeature.on_register()
        
        result = self.CounterFeature.increment()
        assert result == 1
        assert self.CounterFeature.get_count() == 1
        
        result = self.CounterFeature.increment(5)
        assert result == 6
        assert self.CounterFeature.get_count() == 6
    
    def test_decrement_decreases_counter(self):
        """Test that decrement decreases the counter."""
        self.CounterFeature.on_register()
        self.CounterFeature._counter = 10
        
        result = self.CounterFeature.decrement()
        assert result == 9
        
        result = self.CounterFeature.decrement(5)
        assert result == 4
    
    def test_reset_sets_counter_to_zero(self):
        """Test that reset sets the counter to zero."""
        self.CounterFeature.on_register()
        self.CounterFeature._counter = 100
        
        result = self.CounterFeature.reset()
        assert result == 0
        assert self.CounterFeature.get_count() == 0
    
    def test_increment_publishes_event(self):
        """Test that increment publishes counter_changed event."""
        self.CounterFeature.on_register()
        
        received_events = []
        
        def callback(event):
            received_events.append(event)
        
        EventBus.subscribe("counter_changed", callback)
        
        self.CounterFeature.increment(5)
        
        assert len(received_events) == 1
        assert received_events[0].data["value"] == 5
        assert received_events[0].data["change"] == 5
    
    def test_disabled_feature_does_not_increment(self):
        """Test that disabled feature does not increment."""
        self.CounterFeature._is_enabled = False
        self.CounterFeature._counter = 0
        
        result = self.CounterFeature.increment()
        
        assert result == 0
        assert self.CounterFeature.get_count() == 0


class TestExampleListenerFeature:
    """Tests for example_listener feature."""
    
    def setup_method(self):
        """Reset state before each test."""
        ModuleRegistry.clear()
        EventBus.clear()
        
        # Import features
        from modules.example_counter import Feature as CounterFeature
        from modules.example_listener import Feature as ListenerFeature
        
        # Reset counter
        CounterFeature._counter = 0
        CounterFeature._is_enabled = False
        
        # Reset listener
        ListenerFeature._event_log = []
        ListenerFeature._is_enabled = False
        
        self.CounterFeature = CounterFeature
        self.ListenerFeature = ListenerFeature
    
    def test_dependencies_declared(self):
        """Test that listener declares dependency on counter."""
        assert "example_counter" in self.ListenerFeature.DEPENDENCIES
    
    def test_on_register_subscribes_to_events(self):
        """Test that on_register subscribes to counter events."""
        # Register counter first (dependency)
        ModuleRegistry.register_feature(self.CounterFeature)
        self.CounterFeature.on_register()
        
        # Register listener
        self.ListenerFeature.on_register()
        
        # Check subscriptions exist
        assert EventBus.get_subscriber_count("counter_changed") >= 1
        assert EventBus.get_subscriber_count("counter_reset") >= 1
    
    def test_listener_receives_counter_events(self):
        """Test that listener receives events from counter."""
        # Setup
        ModuleRegistry.register_feature(self.CounterFeature)
        self.CounterFeature.on_register()
        self.ListenerFeature.on_register()
        
        # Trigger counter change
        self.CounterFeature.increment(10)
        
        # Check listener received event
        event_log = self.ListenerFeature.get_event_log()
        assert len(event_log) == 1
        assert event_log[0]["type"] == "counter_changed"
        assert event_log[0]["value"] == 10
    
    def test_trigger_counter_increment_uses_call_feature(self):
        """Test inter-feature communication via call_feature."""
        # Setup
        ModuleRegistry.register_feature(self.CounterFeature)
        self.CounterFeature.on_register()
        self.ListenerFeature.on_register()
        
        # Use listener to trigger counter increment
        result = self.ListenerFeature.trigger_counter_increment(5)
        
        assert result == 5
        assert self.CounterFeature.get_count() == 5
    
    def test_get_api_returns_methods(self):
        """Test that get_api returns the expected methods."""
        api = self.ListenerFeature.get_api()
        
        assert "get_event_log" in api
        assert "clear_event_log" in api
        assert "get_event_count" in api
        assert "trigger_counter_increment" in api
    
    def test_clear_event_log(self):
        """Test that clear_event_log clears the log."""
        self.ListenerFeature._event_log = [{"type": "test"}]
        
        self.ListenerFeature.clear_event_log()
        
        assert len(self.ListenerFeature.get_event_log()) == 0
    
    def test_on_unregister_unsubscribes(self):
        """Test that on_unregister unsubscribes from events."""
        self.ListenerFeature.on_register()
        initial_count = EventBus.get_subscriber_count("counter_changed")
        
        self.ListenerFeature.on_unregister()
        
        # Subscriber count should decrease
        assert EventBus.get_subscriber_count("counter_changed") < initial_count


class TestInterFeatureCommunication:
    """Integration tests for inter-feature communication."""
    
    def setup_method(self):
        """Reset state before each test."""
        ModuleRegistry.clear()
        EventBus.clear()
        
        from modules.example_counter import Feature as CounterFeature
        from modules.example_listener import Feature as ListenerFeature
        
        CounterFeature._counter = 0
        CounterFeature._is_enabled = False
        ListenerFeature._event_log = []
        ListenerFeature._is_enabled = False
        
        self.CounterFeature = CounterFeature
        self.ListenerFeature = ListenerFeature
    
    def test_full_workflow(self):
        """Test complete workflow with both features."""
        # Register features in dependency order
        ModuleRegistry.register_feature(self.CounterFeature)
        self.CounterFeature.on_register()
        
        ModuleRegistry.register_feature(self.ListenerFeature)
        self.ListenerFeature.on_register()
        
        # Perform operations
        self.CounterFeature.increment(5)
        self.CounterFeature.increment(3)
        self.CounterFeature.reset()
        
        # Verify listener received all events
        event_log = self.ListenerFeature.get_event_log()
        assert len(event_log) == 3
        
        # Verify event types
        assert event_log[0]["type"] == "counter_changed"
        assert event_log[1]["type"] == "counter_changed"
        assert event_log[2]["type"] == "counter_reset"
    
    def test_call_feature_works_through_registry(self):
        """Test that call_feature works through ModuleRegistry."""
        # Register counter
        ModuleRegistry.register_feature(self.CounterFeature)
        self.CounterFeature.on_register()
        
        # Call through registry
        result = ModuleRegistry.call("example_counter", "increment", 10)
        
        assert result == 10
        assert self.CounterFeature.get_count() == 10
