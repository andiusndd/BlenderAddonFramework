---
description: Add a new system service to the SYSTEM layer
---

# Add New System Service

Create a new service in the SYSTEM layer of the framework.

## Service Locations

| Location | Purpose | Examples |
|----------|---------|----------|
| `SYSTEM/base_services/` | Core functionality | feature_flags, preset_manager |
| `SYSTEM/advanced_services/` | Optional features | event_system, async_tasks, profiler |
| `SYSTEM/v2_services/` | Next-gen features | multi_addon, ai_assistant |

## Step 1: Create Service File

Create `SYSTEM/[layer]/my_service.py`:

```python
"""
My Service - Description of what this service does.

Usage:
    from SYSTEM.advanced_services.my_service import MyService
    MyService.do_something()
"""

from __future__ import annotations
import threading
from typing import ClassVar, Optional, Any

from AUDIT.logger import log


class MyService:
    """
    My Service implementation.
    
    Thread-safe singleton pattern with lazy initialization.
    """
    
    _instance: ClassVar[Optional['MyService']] = None
    _lock: ClassVar[threading.RLock] = threading.RLock()
    _initialized: ClassVar[bool] = False
    
    def __init__(self) -> None:
        """Private constructor. Use get_instance() instead."""
        self._data: dict[str, Any] = {}
    
    @classmethod
    def get_instance(cls) -> 'MyService':
        """Get singleton instance (thread-safe)."""
        with cls._lock:
            if cls._instance is None:
                cls._instance = cls()
            return cls._instance
    
    @classmethod
    def initialize(cls) -> None:
        """Initialize the service. Called during addon startup."""
        with cls._lock:
            if cls._initialized:
                return
            
            log("Initializing MyService...", 'INFO', 'SYSTEM')
            instance = cls.get_instance()
            # Initialization logic here
            cls._initialized = True
            log("MyService initialized", 'DEBUG', 'SYSTEM')
    
    @classmethod
    def shutdown(cls) -> None:
        """Cleanup when addon unloads."""
        with cls._lock:
            if not cls._initialized:
                return
            
            log("Shutting down MyService...", 'INFO', 'SYSTEM')
            # Cleanup logic here
            cls._initialized = False
            cls._instance = None
    
    # =========================================================================
    # PUBLIC METHODS
    # =========================================================================
    
    @classmethod
    def do_something(cls, param: str) -> str:
        """
        Example public method.
        
        Args:
            param: Description of parameter
            
        Returns:
            Description of return value
        """
        with cls._lock:
            instance = cls.get_instance()
            log(f"Doing something with: {param}", 'DEBUG', 'MY_SERVICE')
            return f"Result: {param}"
    
    @classmethod
    def get_data(cls, key: str) -> Optional[Any]:
        """Get data by key."""
        with cls._lock:
            return cls.get_instance()._data.get(key)
    
    @classmethod
    def set_data(cls, key: str, value: Any) -> None:
        """Set data by key."""
        with cls._lock:
            cls.get_instance()._data[key] = value


# =========================================================================
# BLENDER REGISTRATION (if service needs UI)
# =========================================================================

def register() -> None:
    """Register Blender classes if needed."""
    MyService.initialize()


def unregister() -> None:
    """Unregister Blender classes if needed."""
    MyService.shutdown()
```

## Step 2: Register Service

Add to `CORE/addon_manager.py` in the `startup()` method:

```python
def startup(self):
    # ... existing code ...
    
    # Initialize your service
    from SYSTEM.advanced_services import my_service
    my_service.register()
```

And in `shutdown()`:

```python
def shutdown(self):
    # ... existing code ...
    
    # Shutdown your service
    from SYSTEM.advanced_services import my_service
    my_service.unregister()
```

## Step 3: Add Documentation

Update `DOCS/API_REFERENCE.md`:

```markdown
### MyService

**Location**: `SYSTEM/advanced_services/my_service.py`

#### Methods

##### `do_something(param: str) -> str`
Description of method.

**Example**:
```python
from SYSTEM.advanced_services.my_service import MyService
result = MyService.do_something("test")
```
```

## Service Patterns

### Pattern 1: Static Utility Class

For stateless operations:

```python
class MyUtility:
    """Stateless utility methods."""
    
    @staticmethod
    def process(data: str) -> str:
        return data.upper()
    
    @staticmethod
    def validate(data: str) -> bool:
        return len(data) > 0
```

### Pattern 2: Event-Based Service

For services that react to events:

```python
class MyEventService:
    _subscribed: ClassVar[bool] = False
    
    @classmethod
    def initialize(cls) -> None:
        if cls._subscribed:
            return
        
        from SYSTEM.advanced_services.event_system import EventBus
        EventBus.subscribe("feature_registered", cls._on_feature_registered)
        cls._subscribed = True
    
    @classmethod
    def shutdown(cls) -> None:
        if not cls._subscribed:
            return
        
        from SYSTEM.advanced_services.event_system import EventBus
        EventBus.unsubscribe("feature_registered", cls._on_feature_registered)
        cls._subscribed = False
    
    @classmethod
    def _on_feature_registered(cls, event) -> None:
        log(f"Feature registered: {event.data}", 'DEBUG', 'MY_SERVICE')
```

### Pattern 3: Manager with Persistence

For services that save/load data:

```python
import json
from pathlib import Path
import bpy


class MyManager:
    _data: ClassVar[dict] = {}
    
    @classmethod
    def _get_config_path(cls) -> Path:
        return Path(bpy.utils.user_resource('SCRIPTS')) / "presets" / "my_config.json"
    
    @classmethod
    def load(cls) -> None:
        path = cls._get_config_path()
        if path.exists():
            try:
                with open(path, 'r') as f:
                    cls._data = json.load(f)
                log("Config loaded", 'DEBUG', 'MY_MANAGER')
            except Exception as e:
                log(f"Failed to load config: {e}", 'ERROR', 'MY_MANAGER')
    
    @classmethod
    def save(cls) -> None:
        path = cls._get_config_path()
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            with open(path, 'w') as f:
                json.dump(cls._data, f, indent=2)
            log("Config saved", 'DEBUG', 'MY_MANAGER')
        except Exception as e:
            log(f"Failed to save config: {e}", 'ERROR', 'MY_MANAGER')
```

## Testing Your Service

```python
# In Blender console or test file
from SYSTEM.advanced_services.my_service import MyService

# Test initialization
MyService.initialize()

# Test methods
result = MyService.do_something("test")
assert result == "Result: test"

# Test shutdown
MyService.shutdown()
```

## Best Practices

1. **Thread Safety**: Use `threading.RLock` for all shared state
2. **Lazy Initialization**: Don't do heavy work in `__init__`
3. **Graceful Shutdown**: Always cleanup in `shutdown()`
4. **Logging**: Use `log()` for all output
5. **Type Hints**: Add type hints for all public methods
6. **Documentation**: Document all public methods
7. **Error Handling**: Catch and log exceptions

## Verification Checklist

- [ ] Service initializes without errors
- [ ] Service shuts down cleanly
- [ ] Thread-safe operations
- [ ] Proper logging
- [ ] Documentation added
- [ ] Registered in addon_manager.py
