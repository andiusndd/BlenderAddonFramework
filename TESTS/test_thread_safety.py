"""
Property-based tests for Thread Safety.

**Feature: framework-improvements, Property 4: ModuleRegistry Thread Safety**
**Feature: framework-improvements, Property 5: EventBus Thread Safety**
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
from hypothesis import given, strategies as st, settings
import threading
import time
from typing import Type
from concurrent.futures import ThreadPoolExecutor, as_completed

from FEATURE.module_registry import ModuleRegistry
from FEATURE.feature_base import FeatureBase
from SYSTEM.advanced_services.event_system import EventBus, Event


def create_mock_feature(feature_id: str) -> Type[FeatureBase]:
    """Create a mock feature class for testing."""
    class MockFeature(FeatureBase):
        FEATURE_ID = feature_id
        FEATURE_NAME = f"Mock {feature_id}"
        FEATURE_VERSION = "1.0.0"
        DEPENDENCIES = []
        
        @classmethod
        def get_api(cls):
            return {"get_id": lambda: feature_id}
    
    return MockFeature


class TestModuleRegistryThreadSafety:
    """
    **Feature: framework-improvements, Property 4: ModuleRegistry Thread Safety**
    **Validates: Requirements 4.1**
    """
    
    def setup_method(self):
        """Clear registry before each test."""
        ModuleRegistry.clear()
    
    @given(st.integers(min_value=5, max_value=20))
    @settings(max_examples=100)
    def test_concurrent_register_no_data_loss(self, num_features: int):
        """
        Property 4: Concurrent register operations should not lose data.
        All features should be registered without corruption.
        """
        ModuleRegistry.clear()
        
        features = [create_mock_feature(f"feature_{i}") for i in range(num_features)]
        results = []
        
        def register_feature(feature):
            return ModuleRegistry.register_feature(feature)
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(register_feature, f) for f in features]
            results = [f.result() for f in as_completed(futures)]
        
        # All registrations should succeed
        assert all(results), "All registrations should succeed"
        
        # All features should be retrievable
        registered = ModuleRegistry.get_all_features()
        assert len(registered) == num_features, \
            f"Expected {num_features} features, got {len(registered)}"
    
    @given(st.integers(min_value=5, max_value=15))
    @settings(max_examples=100)
    def test_concurrent_read_write(self, num_operations: int):
        """
        Property 4: Concurrent read and write operations should be consistent.
        """
        ModuleRegistry.clear()
        
        # Pre-register some features
        for i in range(5):
            ModuleRegistry.register_feature(create_mock_feature(f"initial_{i}"))
        
        errors = []
        
        def read_operation():
            try:
                features = ModuleRegistry.get_all_features()
                for f in features:
                    ModuleRegistry.get_feature(f.FEATURE_ID)
            except Exception as e:
                errors.append(str(e))
        
        def write_operation(idx):
            try:
                ModuleRegistry.register_feature(create_mock_feature(f"new_{idx}"))
            except Exception as e:
                errors.append(str(e))
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = []
            for i in range(num_operations):
                futures.append(executor.submit(read_operation))
                futures.append(executor.submit(write_operation, i))
            
            for f in as_completed(futures):
                f.result()
        
        assert len(errors) == 0, f"Errors during concurrent operations: {errors}"
    
    @given(st.integers(min_value=3, max_value=10))
    @settings(max_examples=100)
    def test_concurrent_call(self, num_calls: int):
        """
        Property 4: Concurrent API calls should work correctly.
        """
        ModuleRegistry.clear()
        
        # Register a feature with an API
        feature = create_mock_feature("callable_feature")
        ModuleRegistry.register_feature(feature)
        
        results = []
        
        def call_api():
            result = ModuleRegistry.call("callable_feature", "get_id")
            return result
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(call_api) for _ in range(num_calls)]
            results = [f.result() for f in as_completed(futures)]
        
        # All calls should return the correct value
        assert all(r == "callable_feature" for r in results), \
            "All API calls should return correct value"


class TestEventBusThreadSafety:
    """
    **Feature: framework-improvements, Property 5: EventBus Thread Safety**
    **Validates: Requirements 4.2**
    """
    
    def setup_method(self):
        """Clear EventBus before each test."""
        EventBus.clear()
    
    @given(st.integers(min_value=5, max_value=20))
    @settings(max_examples=100)
    def test_concurrent_subscribe(self, num_subscribers: int):
        """
        Property 5: Concurrent subscribe operations should not lose subscribers.
        """
        EventBus.clear()
        
        callbacks = []
        
        def create_callback(idx):
            def callback(event):
                pass
            return callback
        
        def subscribe_callback(idx):
            cb = create_callback(idx)
            callbacks.append(cb)
            EventBus.subscribe("test_event", cb)
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(subscribe_callback, i) for i in range(num_subscribers)]
            for f in as_completed(futures):
                f.result()
        
        # All subscribers should be registered
        count = EventBus.get_subscriber_count("test_event")
        assert count == num_subscribers, \
            f"Expected {num_subscribers} subscribers, got {count}"
    
    @given(st.integers(min_value=5, max_value=15))
    @settings(max_examples=100)
    def test_concurrent_publish(self, num_publishers: int):
        """
        Property 5: Concurrent publish operations should deliver all events.
        """
        EventBus.clear()
        
        received_events = []
        lock = threading.Lock()
        
        def callback(event):
            with lock:
                received_events.append(event.data.get("id"))
        
        EventBus.subscribe("test_event", callback)
        
        def publish_event(idx):
            EventBus.publish("test_event", data={"id": idx}, sender="test")
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(publish_event, i) for i in range(num_publishers)]
            for f in as_completed(futures):
                f.result()
        
        # Small delay to ensure all callbacks complete
        time.sleep(0.1)
        
        # All events should be received
        assert len(received_events) == num_publishers, \
            f"Expected {num_publishers} events, got {len(received_events)}"
    
    @given(st.integers(min_value=3, max_value=10))
    @settings(max_examples=100)
    def test_concurrent_subscribe_publish(self, num_operations: int):
        """
        Property 5: Mixed concurrent subscribe and publish should work correctly.
        """
        EventBus.clear()
        
        errors = []
        
        def subscribe_op(idx):
            try:
                EventBus.subscribe(f"event_{idx}", lambda e: None)
            except Exception as e:
                errors.append(str(e))
        
        def publish_op(idx):
            try:
                EventBus.publish(f"event_{idx % 3}", data={"idx": idx})
            except Exception as e:
                errors.append(str(e))
        
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = []
            for i in range(num_operations):
                futures.append(executor.submit(subscribe_op, i))
                futures.append(executor.submit(publish_op, i))
            
            for f in as_completed(futures):
                f.result()
        
        assert len(errors) == 0, f"Errors during concurrent operations: {errors}"
