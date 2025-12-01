"""
Pytest configuration and fixtures.
Provides mock for bpy module when running tests outside Blender.
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

# Mock bpy module BEFORE any other imports
if 'bpy' not in sys.modules:
    bpy_mock = MagicMock()
    bpy_mock.utils.user_resource.return_value = "/tmp/blender_test"
    sys.modules['bpy'] = bpy_mock

# Now safe to import pytest
import pytest


def pytest_configure(config):
    """Called after command line options have been parsed."""
    pass


@pytest.fixture
def clean_registry():
    """Fixture to provide a clean registry for tests."""
    from FEATURE.module_registry import ModuleRegistry
    ModuleRegistry.clear()
    yield ModuleRegistry
    ModuleRegistry.clear()


@pytest.fixture
def clean_eventbus():
    """Fixture to provide a clean EventBus for tests."""
    from SYSTEM.advanced_services.event_system import EventBus
    EventBus.clear()
    yield EventBus
    EventBus.clear()
