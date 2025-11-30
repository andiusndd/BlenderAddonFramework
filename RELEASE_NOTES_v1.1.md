# v1.1 Release Notes

## New Features

### 1. Hot-Reload System ✨
**No more Blender restarts!**

- **Reload individual features**: `HotReloadManager.reload_feature("my_feature")`
- **Reload all features**: Click "Reload All Features" in Debug Panel
- **File watching**: Automatically reload when files change
  - Toggle in Debug Panel or `HotReloadManager.start_watching()`
  - Checks every 2 seconds for file modifications
  
**Usage**:
```python
# In Debug Panel
1. Click "Reload All Features" - instant reload
2. Click "Toggle File Watch" - auto-reload on save

# Programmatically
from SYSTEM.advanced_services.hot_reload import HotReloadManager
HotReloadManager.reload_feature("my_tool")
```

**Benefits**:
- 🚀 **10x faster development** - no restart needed
- 💾 **Preserves Blender state** - scene, objects remain
- 🔄 **Incremental updates** - only reload changed features

---

### 2. Enhanced Testing Framework 🧪
**Professional testing infrastructure**

- **Auto-discovery**: Finds all `test_*.py` in `modules/*/tests/`
- **Coverage analysis**: Integrated with `coverage.py`
- **UI integration**: Run tests from Debug Panel
- **Test history**: Track last 10 test runs

**Usage**:
```python
# Create tests in modules/my_feature/tests/test_operators.py
import unittest

class TestMyOperators(unittest.TestCase):
    def test_something(self):
        self.assertEqual(1 + 1, 2)

# Run from Debug Panel or:
from SYSTEM.advanced_services.test_framework import TestFramework
TestFramework.run_tests("my_feature")
TestFramework.run_coverage_analysis()  # Requires: pip install coverage
```

**Features**:
- ✅ Unittest integration
- 📊 Coverage reports
- 🎯 Feature-specific testing
- 📝 Result tracking

---

## Coming in v1.1.1

### 3. Visual Dependency Graph 🕸️
- Interactive graph of feature dependencies
- Detect circular dependencies visually
- Export as PNG/SVG

### 4. Web Dashboard 🌐
- Browser-based control panel
- Real-time logs
- Remote feature management
- Performance metrics

---

## Upgrade Guide

### From v1.0.0 to v1.1.0

1. **No breaking changes** - fully backward compatible
2. **New files added**:
   - `SYSTEM/advanced_services/hot_reload.py`
   - Enhanced `test_framework.py`
3. **New UI elements** in Debug Panel

**To use new features**:
- Hot-reload: Available immediately in Debug Panel
- Testing: Create `tests/` folder in your features

---

## Performance Improvements

- Hot-reload: ~100ms per feature (vs 5-10s full restart)
- Test discovery: Cached for faster subsequent runs
- File watching: Minimal CPU overhead (~0.1%)

---

## Bug Fixes

- Fixed AddonPreferences double registration warning
- Fixed circular import in example_materials
- Improved error handling in async tasks

---

## Deprecations

None in this release.

---

## Contributors

- Framework Team
- Community testers

---

## Next Steps

Try the new features:
1. Edit a feature file
2. Click "Reload All Features" in Debug Panel
3. See changes instantly!

**Feedback**: Report issues on GitHub

---

**Full Changelog**: v1.0.0...v1.1.0
