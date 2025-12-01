# Release Notes v1.2.0

## 🎉 What's New in v1.2

### 🔄 Dependency Resolution with Topological Sort

Features now load in the correct dependency order using Kahn's algorithm.

**Before v1.2**: Features loaded in arbitrary order, causing potential issues when Feature B depends on Feature A.

**After v1.2**: The framework automatically sorts features so dependencies load first.

```python
class Feature(FeatureBase):
    FEATURE_ID = "my_feature"
    DEPENDENCIES = ["example_counter"]  # Will load after example_counter
```

**Circular Dependency Detection**: The framework now detects and reports circular dependencies:
```
ERROR: Circular dependency detected: feature_a -> feature_b -> feature_a
```

---

### 📝 Type Hints for Core Modules

All core modules now have complete type annotations for better IDE support:

- `FeatureBase` - Class attributes and method signatures
- `ModuleRegistry` - All public methods with return types
- `EventBus` - Subscribe, publish, unsubscribe methods
- `AddonLogger` - Log function and utility methods

**Benefits**:
- Autocomplete in IDEs (VS Code, PyCharm)
- Catch type errors early
- Better documentation

---

### 🔒 Thread Safety

`ModuleRegistry` and `EventBus` are now thread-safe using `threading.RLock`:

```python
# Safe to call from multiple threads
ModuleRegistry.register_feature(MyFeature)
EventBus.publish("my_event", data={"key": "value"})
```

**Use cases**:
- Async tasks accessing registry
- Background threads publishing events
- Concurrent feature operations

---

### 🧪 Property-Based Testing

New testing infrastructure using Hypothesis:

```bash
# Run all tests
python run_tests.py

# Run with verbose output
python run_tests.py -v
```

**Test coverage**:
- Topological sort correctness
- Cycle detection completeness
- Missing dependency handling
- Thread safety for concurrent operations

---

### 📚 Example Features

Two complete example features demonstrating best practices:

**`example_counter`**:
- All lifecycle hooks (on_validate, on_register, on_unregister, on_enable, on_disable)
- API exposure via get_api()
- EventBus publishing

**`example_listener`**:
- Dependency declaration
- EventBus subscription
- Inter-feature communication via call_feature()

---

## 📁 New Files

| File | Description |
|------|-------------|
| `run_tests.py` | Test runner script (mocks bpy) |
| `requirements-dev.txt` | Development dependencies |
| `TESTS/conftest.py` | Pytest configuration |
| `TESTS/test_dependency_resolution.py` | Property tests for dependencies |
| `TESTS/test_thread_safety.py` | Property tests for thread safety |
| `TESTS/test_example_features.py` | Unit tests for examples |
| `modules/example_counter/` | Example feature |
| `modules/example_listener/` | Example feature with dependencies |

---

## 🔧 Updated Files

| File | Changes |
|------|---------|
| `FEATURE/auto_discovery.py` | Kahn's algorithm, cycle detection |
| `FEATURE/feature_base.py` | Type hints |
| `FEATURE/module_registry.py` | Type hints, thread safety |
| `AUDIT/logger.py` | Type hints |
| `SYSTEM/advanced_services/event_system.py` | Type hints, thread safety |
| `.agent/workflows/*` | All workflows updated |

---

## ⬆️ Upgrade Guide

### From v1.1 to v1.2

1. **No breaking changes** - Existing code works without modification

2. **Optional improvements**:
   - Add type hints to your features
   - Declare dependencies explicitly
   - Use the new example features as reference

3. **Run tests**:
   ```bash
   pip install -r requirements-dev.txt
   python run_tests.py
   ```

---

## 🐛 Bug Fixes

- Fixed potential race conditions in ModuleRegistry
- Fixed potential race conditions in EventBus
- Improved error messages for dependency issues

---

## 📖 Documentation

- Updated README.md with v1.2 features
- Updated CHANGELOG.md
- New workflow: `run-tests.md`
- Improved all existing workflows

---

## 🔜 Coming in v2.0

- Multi-addon orchestration
- Cloud collaboration
- AI-assisted generation
- Visual feature editor
