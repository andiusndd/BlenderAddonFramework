---
description: Debug common framework issues
---

# Debug Framework Issues

Comprehensive troubleshooting guide for the Blender Addon Framework.

## Quick Diagnostics

```python
# In Blender console
from AUDIT.logger import AddonLogger
from FEATURE.module_registry import ModuleRegistry

# View recent logs
for log in AddonLogger.get_recent_logs(20):
    print(f"[{log['level']}] [{log['category']}] {log['message']}")

# List registered features
for feature in ModuleRegistry.get_all_features():
    print(f"- {feature.FEATURE_ID}: {feature.FEATURE_NAME}")
```

## Issue: Feature Not Loading

### Symptoms
- Feature doesn't appear in Blender UI
- No errors in console

### Diagnosis

1. **Check console for errors**:
   - Windows: Window → Toggle System Console
   - macOS/Linux: Launch Blender from terminal

2. **Check feature structure**:
   ```
   modules/my_feature/
   ├── __init__.py  ← Must have Feature class
   ├── operators.py
   └── panels.py
   ```

3. **Verify Feature class**:
   ```python
   # __init__.py must have:
   class Feature(FeatureBase):
       FEATURE_ID = "my_feature"  # Must match folder name
       FEATURE_NAME = "My Feature"
       FEATURE_VERSION = "1.0.0"
   ```

4. **Check registration**:
   ```python
   @classmethod
   def on_register(cls):
       from . import operators, panels
       operators.register()  # Must call register
       panels.register()
   ```

### Solutions

**Missing Feature class**:
```python
from FEATURE.feature_base import FeatureBase

class Feature(FeatureBase):
    FEATURE_ID = "my_feature"
    FEATURE_NAME = "My Feature"
    # ...
```

**FEATURE_ID mismatch**:
```python
# Folder: modules/my_tool/
# FEATURE_ID must be "my_tool"
FEATURE_ID = "my_tool"  # Not "my_feature"
```

---

## Issue: Import Errors

### Symptoms
- `ImportError` or `ModuleNotFoundError`
- Circular import warnings

### Diagnosis

```python
# Check import chain
import sys
print([m for m in sys.modules if 'my_feature' in m])
```

### Solutions

**Circular import**:
```python
# ❌ Don't import at module level
from FEATURE.module_registry import ModuleRegistry
feature = ModuleRegistry.get_feature("other")

# ✅ Import inside function
def my_function():
    from FEATURE.module_registry import ModuleRegistry
    feature = ModuleRegistry.get_feature("other")
```

**Lazy import in draw()**:
```python
def draw(self, context):
    # Import here, not at top of file
    from CORE.icons import Icons
    layout.label(icon=Icons.STATUS_ACTIVE)
```

**Use call_feature() instead of direct import**:
```python
# ❌ Direct import creates coupling
from modules.other_feature import Feature as OtherFeature
result = OtherFeature.some_method()

# ✅ Use call_feature for loose coupling
result = cls.call_feature("other_feature", "some_method")
```

---

## Issue: Registration Errors

### Symptoms
- "class already registered" error
- Duplicate operators/panels

### Diagnosis

```python
# Check registered classes
import bpy
print([c for c in dir(bpy.types) if 'MY_FEATURE' in c])
```

### Solutions

**Proper unregister order**:
```python
def unregister():
    # Reverse order of registration
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
```

**Check for duplicates**:
```python
# Ensure unique bl_idname
class MY_FEATURE_OT_action(bpy.types.Operator):
    bl_idname = "my_feature.action"  # Must be unique
```

**Hot-reload issues**:
- Use framework's Hot-Reload feature
- Or restart Blender completely

---

## Issue: Dependency Errors

### Symptoms
- "Missing dependency" in audit
- Feature loads before its dependency

### Diagnosis

```python
from FEATURE.module_registry import ModuleRegistry

feature = ModuleRegistry.get_feature("my_feature")
print(f"Dependencies: {feature.DEPENDENCIES}")

# Check if dependency exists
for dep in feature.DEPENDENCIES:
    exists = ModuleRegistry.get_feature(dep) is not None
    print(f"  {dep}: {'✅' if exists else '❌'}")
```

### Solutions

**Declare dependencies**:
```python
class Feature(FeatureBase):
    FEATURE_ID = "my_feature"
    DEPENDENCIES = ["example_counter"]  # Must exist
```

**Check dependency exists**:
```python
@classmethod
def on_validate(cls) -> bool:
    from FEATURE.module_registry import ModuleRegistry
    for dep in cls.DEPENDENCIES:
        if not ModuleRegistry.get_feature(dep):
            cls.log(f"Missing dependency: {dep}", 'ERROR')
            return False
    return True
```

---

## Issue: EventBus Problems

### Symptoms
- Events not received
- Duplicate event handling
- Memory leaks

### Diagnosis

```python
from SYSTEM.advanced_services.event_system import EventBus

# Check subscriber count
count = EventBus.get_subscriber_count("my_event")
print(f"Subscribers for 'my_event': {count}")
```

### Solutions

**Always unsubscribe**:
```python
@classmethod
def on_register(cls):
    EventBus.subscribe("event", cls._handler)

@classmethod
def on_unregister(cls):
    EventBus.unsubscribe("event", cls._handler)  # Important!
```

**Check if enabled before handling**:
```python
@classmethod
def _on_event(cls, event):
    if not cls._is_enabled:
        return  # Skip if disabled
    # Handle event
```

**Use consistent callback reference**:
```python
# ❌ Lambda creates new reference each time
EventBus.subscribe("event", lambda e: cls.handle(e))

# ✅ Use method reference
EventBus.subscribe("event", cls._on_event)
```

---

## Issue: Thread Safety Problems

### Symptoms
- Random crashes
- Data corruption
- Race conditions

### Diagnosis

```python
import threading
print(f"Current thread: {threading.current_thread().name}")
print(f"Active threads: {threading.active_count()}")
```

### Solutions

**Use thread-safe classes**:
- `ModuleRegistry` - Thread-safe with RLock
- `EventBus` - Thread-safe with RLock

**For custom state**:
```python
import threading

class MyFeature(FeatureBase):
    _lock = threading.RLock()
    _data = {}
    
    @classmethod
    def set_data(cls, key, value):
        with cls._lock:
            cls._data[key] = value
```

---

## Issue: Performance Problems

### Diagnosis

```python
from SYSTEM.advanced_services.profiler import Profiler

@Profiler.profile
def slow_function():
    # This will be profiled
    pass
```

### Solutions

**Use async for heavy operations**:
```python
from SYSTEM.advanced_services.async_tasks import AsyncTaskManager

def heavy_task(data):
    # Long computation
    return result

def on_complete(result):
    print(f"Done: {result}")

AsyncTaskManager.add_task(heavy_task, args=(data,), callback=on_complete)
```

**Avoid work in draw()**:
```python
def draw(self, context):
    # ❌ Don't do heavy computation here
    result = expensive_calculation()
    
    # ✅ Cache results
    if not hasattr(self, '_cached_result'):
        self._cached_result = expensive_calculation()
    result = self._cached_result
```

---

## Debug Logging

Enable verbose logging:

```python
from AUDIT.logger import log

# Log levels: DEBUG, INFO, WARNING, ERROR
log("Detailed debug info", 'DEBUG', 'MY_FEATURE')
log("General information", 'INFO', 'MY_FEATURE')
log("Warning message", 'WARNING', 'MY_FEATURE')
log("Error occurred", 'ERROR', 'MY_FEATURE')
```

View logs:
- Framework Debug panel in Blender
- Or: `AddonLogger.get_recent_logs(50)`

---

## Getting Help

1. Check `DOCS/FAQ.md`
2. Review `DOCS/API_REFERENCE.md`
3. Study example modules:
   - `modules/example_counter/`
   - `modules/example_listener/`
4. Run full audit for diagnostics
5. Check Blender console for errors
