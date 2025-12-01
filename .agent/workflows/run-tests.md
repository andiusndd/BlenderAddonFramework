---
description: Run unit tests and property-based tests
---

# Run Tests

Guide to running tests for the Blender Addon Framework.

## Quick Start

```bash
# Run all tests
python run_tests.py

# Run with verbose output
python run_tests.py -v

# Run specific test file
python run_tests.py TESTS/test_example_features.py

# Run specific test class
python run_tests.py TESTS/test_example_features.py::TestExampleCounterFeature

# Run specific test
python run_tests.py TESTS/test_example_features.py::TestExampleCounterFeature::test_increment_increases_counter
```

## Test Types

### Unit Tests

Test specific examples and edge cases:

```python
# TESTS/test_example_features.py

class TestExampleCounterFeature:
    def test_increment_increases_counter(self):
        """Test that increment increases the counter."""
        self.CounterFeature.on_register()
        
        result = self.CounterFeature.increment()
        assert result == 1
        
        result = self.CounterFeature.increment(5)
        assert result == 6
```

### Property-Based Tests

Test universal properties across random inputs using Hypothesis:

```python
# TESTS/test_dependency_resolution.py

from hypothesis import given, strategies as st, settings

class TestTopologicalSort:
    @given(dag_features_strategy())
    @settings(max_examples=100)
    def test_dependencies_come_before_dependents(self, features):
        """
        Property 1: For any valid DAG, after sorting, every feature
        appears after all of its dependencies.
        """
        sorted_features = FeatureDiscovery._resolve_dependencies(features)
        
        position = {f.FEATURE_ID: i for i, f in enumerate(sorted_features)}
        
        for feature in sorted_features:
            for dep in (feature.DEPENDENCIES or []):
                if dep in position:
                    assert position[dep] < position[feature.FEATURE_ID]
```

## Test Structure

```
TESTS/
├── __init__.py
├── conftest.py                    # Pytest configuration & fixtures
├── test_dependency_resolution.py  # Property tests for dependency resolution
├── test_thread_safety.py          # Property tests for thread safety
└── test_example_features.py       # Unit tests for example features
```

## Writing Tests

### Setup Test File

```python
"""
Tests for my_feature.

**Feature: my-feature**
**Validates: Requirements X.Y**
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock

# Mock bpy before framework imports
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
```

### Test Class Structure

```python
class TestMyFeature:
    """Tests for my_feature."""
    
    def setup_method(self):
        """Reset state before each test."""
        ModuleRegistry.clear()
        EventBus.clear()
        
        from modules.my_feature import Feature
        Feature._is_enabled = False
        self.Feature = Feature
    
    def test_on_register_initializes_state(self):
        """Test that on_register initializes correctly."""
        self.Feature.on_register()
        assert self.Feature._is_enabled is True
    
    def test_api_methods_work(self):
        """Test that API methods work correctly."""
        self.Feature.on_register()
        result = self.Feature.my_method("test")
        assert result == "Result: test"
```

### Property-Based Test

```python
from hypothesis import given, strategies as st, settings

@st.composite
def my_data_strategy(draw):
    """Generate random test data."""
    return {
        "name": draw(st.text(min_size=1, max_size=20)),
        "value": draw(st.integers(min_value=0, max_value=100)),
    }


class TestMyProperty:
    """
    **Feature: my-feature, Property 1: Data Consistency**
    **Validates: Requirements 1.1**
    """
    
    @given(my_data_strategy())
    @settings(max_examples=100)
    def test_data_consistency(self, data):
        """Property: Data should remain consistent after operations."""
        # Setup
        original = data.copy()
        
        # Operation
        result = process_data(data)
        
        # Verify property
        assert result["name"] == original["name"]
```

## Available Fixtures

From `conftest.py`:

```python
@pytest.fixture
def clean_registry():
    """Provides a clean ModuleRegistry."""
    ModuleRegistry.clear()
    yield ModuleRegistry
    ModuleRegistry.clear()


@pytest.fixture
def clean_eventbus():
    """Provides a clean EventBus."""
    EventBus.clear()
    yield EventBus
    EventBus.clear()
```

Usage:

```python
def test_with_fixtures(self, clean_registry, clean_eventbus):
    """Test using fixtures."""
    clean_registry.register_feature(MyFeature)
    clean_eventbus.subscribe("event", callback)
```

## Running Specific Tests

```bash
# Run tests matching pattern
python run_tests.py -k "counter"

# Run tests with specific marker
python run_tests.py -m "slow"

# Run with coverage
python run_tests.py --cov=FEATURE --cov-report=html

# Run and stop on first failure
python run_tests.py -x

# Run with detailed output
python run_tests.py -v --tb=long
```

## Test Configuration

`pytest.ini`:

```ini
[pytest]
testpaths = TESTS
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v --tb=short
```

## Debugging Failed Tests

```bash
# Show print statements
python run_tests.py -s

# Show local variables on failure
python run_tests.py -l

# Drop into debugger on failure
python run_tests.py --pdb

# Run only failed tests from last run
python run_tests.py --lf
```

## Test Coverage

```bash
# Generate coverage report
python run_tests.py --cov=. --cov-report=html

# View report
# Open htmlcov/index.html in browser
```

## CI/CD Integration

```yaml
# .github/workflows/test.yml
name: Tests
on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - run: pip install -r requirements-dev.txt
      - run: python run_tests.py --cov=. --cov-report=xml
```

## Best Practices

1. **Isolate tests**: Each test should be independent
2. **Reset state**: Use `setup_method` to reset state
3. **Mock external dependencies**: Mock `bpy` and other externals
4. **Test edge cases**: Empty inputs, large inputs, invalid inputs
5. **Use property tests**: For universal properties
6. **Document tests**: Explain what each test verifies
7. **Keep tests fast**: Avoid slow operations in tests
