---
description: Debug common framework issues
---

# Debug Framework Issues

Troubleshooting guide for common problems.

## Issue: Feature Not Loading

**Symptoms**: Feature doesn't appear in Blender UI

**Steps**:

1. Check Framework Debug panel for errors

2. Verify feature structure:
   ```
   modules/my_feature/
   ├── __init__.py  (has Feature class)
   ├── operators.py
   └── panels.py
   ```

3. Check Feature class has required attributes:
   ```python
   FEATURE_ID = "my_feature"  # Must match folder name
   FEATURE_NAME = "My Feature"
   FEATURE_VERSION = "1.0.0"
   ```

4. Check console for import errors:
   - Windows: Window → Toggle System Console
   - macOS/Linux: Launch Blender from terminal

5. Verify registration:
   ```python
   @classmethod
   def on_register(cls):
       operators.register()
       panels.register()
   ```

## Issue: Icon Errors

**Symptoms**: Console shows "icon 'X' not found"

**Fix**: See fix-icons.md workflow

Quick fix:
```python
from CORE.icons import Icons
# Use Icons.CONSTANT instead of 'STRING'
```

## Issue: Import/Circular Import Errors

**Symptoms**: ImportError or circular import warnings

**Solutions**:

1. Use lazy imports in draw() methods:
   ```python
   def draw(self, context):
       from CORE.icons import Icons  # Import here, not at top
   ```

2. Use ModuleRegistry for inter-feature communication:
   ```python
   from FEATURE.module_registry import ModuleRegistry
   feature = ModuleRegistry.get_feature("other_feature")
   ```

3. Avoid importing Feature class in panels.py:
   ```python
   # ❌ Don't do this
   from . import Feature
   
   # ✅ Do this instead
   from FEATURE.module_registry import ModuleRegistry
   feature = ModuleRegistry.get_feature("my_feature")
   ```

## Issue: Registration Errors

**Symptoms**: "class already registered" errors

**Causes & Fixes**:

1. **Duplicate code**: Check for duplicate class definitions
   - Search for duplicate `class` statements
   - Check for copy-paste errors

2. **Not unregistering**: Ensure proper unregister:
   ```python
   def unregister():
       for cls in reversed(classes):
           bpy.utils.unregister_class(cls)
   ```

3. **Blender restart needed**: Some changes require restart
   - Or use Hot-Reload feature if available

## Issue: Audit Failures

**Symptoms**: "Audit Failed: N issues found"

**Fix**: See run-audit.md workflow

Common issues:
- Hardcoded icons → use Icons class
- print() statements → use log()
- Missing dependencies → add to DEPENDENCIES
- Circular dependencies → refactor imports

## Issue: Performance Problems

**Debug**:

1. Use Profiler:
   ```python
   from SYSTEM.advanced_services.profiler import Profiler
   
   @Profiler.profile
   def slow_function():
       pass
   ```

2. Check logs in Debug panel for slow operations

3. Use async tasks for heavy operations:
   ```python
   from SYSTEM.advanced_services.async_tasks import AsyncTaskManager
   AsyncTaskManager.add_task(heavy_task, callback=on_done)
   ```

## Debug Logging

Enable verbose logging:
```python
from AUDIT.logger import log

log("Debug info", 'DEBUG', 'MY_FEATURE')
log("Warning", 'WARNING', 'MY_FEATURE')
log("Error", 'ERROR', 'MY_FEATURE')
```

View logs in Framework Debug panel.

## Getting Help

If issues persist:

1. Check DOCS/FAQ.md
2. Review DOCS/API_REFERENCE.md
3. Check example modules for reference
4. Run full audit for diagnostic info
