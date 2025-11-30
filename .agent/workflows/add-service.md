---
description: Add a new system service
---

# Add New System Service

Create a new service in the SYSTEM layer of the framework.

## Service Types

Choose the appropriate layer:

- **Base Services** (`SYSTEM/base_services/`): Core functionality (Registry, Presets, Flags)
- **Advanced Services** (`SYSTEM/advanced_services/`): Optional features (Events, Async, AI)
- **v2 Services** (`SYSTEM/v2_services/`): Next-gen features (Multi-addon, Cloud)

## Steps

1. Create service file in appropriate directory:
   ```
   SYSTEM/[service_type]/my_service.py
   ```

2. Implement service class:
   ```python
   from AUDIT.logger import log
   
   class MyService:
       """
       Description of what this service does
       """
       
       _instance = None
       
       @classmethod
       def get_instance(cls):
           if cls._instance is None:
               cls._instance = cls()
           return cls._instance
       
       def __init__(self):
           self.initialized = False
           
       def initialize(self):
           """Initialize the service"""
           if self.initialized:
               return
           
           log("Initializing MyService...", 'INFO', 'SYSTEM')
           # Initialization logic here
           self.initialized = True
       
       def shutdown(self):
           """Cleanup when unloading"""
           log("Shutting down MyService...", 'INFO', 'SYSTEM')
           # Cleanup logic here
           self.initialized = False
       
       def my_method(self, param):
           """Service method"""
           # Implementation
           pass
   ```

3. Register service in `SYSTEM/__init__.py`:
   ```python
   from .base_services.my_service import MyService
   
   # In register():
   MyService.get_instance().initialize()
   
   # In unregister():
   MyService.get_instance().shutdown()
   ```

4. Create documentation in `DOCS/API_REFERENCE.md`:
   ```markdown
   ### MyService
   
   Description of service.
   
   #### Methods
   - `my_method(param)` - Description
   ```

5. Write tests in `SYSTEM/[service_type]/tests/test_my_service.py`

6. Add example usage in `modules/example_showcase/`

## Service Patterns

**Singleton Pattern** (recommended):
```python
class MyService:
    _instance = None
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance
```

**Manager Pattern**:
```python
class MyManager:
    @staticmethod
    def do_something():
        pass
```

**Event-based Pattern**:
```python
class MyService:
    def __init__(self):
        from SYSTEM.advanced_services.event_system import EventBus
        EventBus.subscribe("event_name", self.on_event)
```

## Testing

Test the service:
```python
from SYSTEM.base_services.my_service import MyService

service = MyService.get_instance()
service.initialize()

# Test methods
result = service.my_method("test")
assert result == expected

service.shutdown()
```
