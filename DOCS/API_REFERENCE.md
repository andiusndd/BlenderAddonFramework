# API Reference

Complete API documentation for the Blender Addon Framework.

---

## CORE Layer

### AddonManager

**Location**: `CORE/addon_manager.py`

#### Methods

##### `get_instance()`
```python
@classmethod
def get_instance(cls) -> AddonManager
```
Returns the singleton instance of AddonManager.

**Example**:
```python
from CORE.addon_manager import AddonManager
manager = AddonManager.get_instance()
```

---

##### `startup()`
```python
def startup() -> None
```
Initializes all framework layers in order:
1. Audit Layer
2. System Services
3. Feature Discovery

**Called by**: `__init__.py` during addon registration

---

##### `shutdown()`
```python
def shutdown() -> None
```
Cleanly shuts down all layers.

**Called by**: `__init__.py` during addon unregistration

---

### Icons

**Location**: `CORE/icons.py`

#### Class: FrameworkIcons

Centralized icon constants for UI consistency.

**Constants**:
```python
STATUS_ACTIVE = 'CHECKMARK'
STATUS_WARNING = 'ERROR'
STATUS_ERROR = 'CANCEL'
STATUS_INFO = 'INFO'

LOG_DEBUG = 'CONSOLE'
LOG_INFO = 'INFO'
LOG_WARNING = 'ERROR'
LOG_ERROR = 'CANCEL'

ACTION_TRASH = 'TRASH'
ACTION_RELOAD = 'FILE_REFRESH'
ACTION_SAVE = 'FILE_TICK'

FEATURE_DEFAULT = 'PLUGIN'
FEATURE_UV = 'UV'
FEATURE_MAT = 'MATERIAL'
```

**Example**:
```python
from CORE.icons import Icons
layout.label(text="Status", icon=Icons.STATUS_ACTIVE)
```

---

## AUDIT Layer

### Logger

**Location**: `AUDIT/logger.py`

#### Function: log()

```python
def log(message: str, level: str = 'INFO', category: str = 'GENERAL') -> None
```

**Parameters**:
- `message`: Log message
- `level`: One of `'DEBUG'`, `'INFO'`, `'WARNING'`, `'ERROR'`
- `category`: Feature/module name for filtering

**Example**:
```python
from AUDIT.logger import log

log("Feature initialized", 'INFO', 'MY_FEATURE')
log("Potential issue detected", 'WARNING', 'MY_FEATURE')
log("Critical error", 'ERROR', 'MY_FEATURE')
```

---

#### Class: AddonLogger

##### `get_recent_logs(count: int = 10)`
```python
@staticmethod
def get_recent_logs(count: int = 10) -> list
```
Returns the most recent log entries.

**Returns**: List of dicts with keys: `level`, `message`, `category`

---

##### `clear_logs()`
```python
@staticmethod
def clear_logs() -> None
```
Clears the log history.

---

### HealthChecker

**Location**: `AUDIT/health_check.py`

#### Methods

##### `check_dependencies(features_map: dict)`
```python
@staticmethod
def check_dependencies(features_map: dict) -> tuple[bool, list]
```

**Parameters**:
- `features_map`: Dict of `{feature_id: feature_instance}`

**Returns**: `(success: bool, issues: list)`

---

##### `check_circular_dependencies(features_map: dict)`
```python
@staticmethod
def check_circular_dependencies(features_map: dict) -> tuple[bool, list]
```

Detects circular dependencies using DFS.

**Returns**: `(success: bool, cycles: list)`

---

### FeatureAuditor

**Location**: `AUDIT/feature_auditor.py`

##### `validate_feature_structure(feature_class)`
```python
@staticmethod
def validate_feature_structure(feature_class) -> bool
```

Validates that a feature has required attributes (`FEATURE_ID`, `FEATURE_NAME`).

---

##### `audit_loaded_features(features_map: dict)`
```python
@staticmethod
def audit_loaded_features(features_map: dict) -> tuple[bool, list]
```

Runs comprehensive audit on all features.

---

## SYSTEM Layer

### Base Services

#### FeatureFlagManager

**Location**: `SYSTEM/base_services/feature_flags.py`

##### `get_instance()`
```python
@classmethod
def get_instance(cls) -> FeatureFlagManager
```

##### `is_enabled(feature_id: str)`
```python
def is_enabled(self, feature_id: str) -> bool
```

**Example**:
```python
from SYSTEM.base_services.feature_flags import is_feature_enabled

if is_feature_enabled("my_feature"):
    # Feature is enabled
    pass
```

##### `set_enabled(feature_id: str, enabled: bool)`
```python
def set_enabled(self, feature_id: str, enabled: bool) -> None
```

---

#### PresetManager

**Location**: `SYSTEM/base_services/preset_manager.py`

##### `save_preset(feature_id: str, preset_name: str, data: dict)`
```python
@staticmethod
def save_preset(feature_id: str, preset_name: str, data: dict) -> bool
```

**Example**:
```python
from SYSTEM.base_services.preset_manager import PresetManager

data = {"color": [1, 0, 0], "size": 2.5}
PresetManager.save_preset("my_feature", "red_large", data)
```

##### `load_preset(feature_id: str, preset_name: str)`
```python
@staticmethod
def load_preset(feature_id: str, preset_name: str) -> dict | None
```

##### `list_presets(feature_id: str)`
```python
@staticmethod
def list_presets(feature_id: str) -> list[str]
```

---

#### APIVersionManager

**Location**: `SYSTEM/base_services/api_versioning.py`

##### `register_version(feature_id: str, version: str)`
```python
@classmethod
def register_version(cls, feature_id: str, version: str) -> None
```

##### `check_compatibility(feature_id: str, required_version: str)`
```python
@classmethod
def check_compatibility(cls, feature_id: str, required_version: str) -> bool
```

##### `@deprecated` decorator
```python
@APIVersionManager.deprecated(since_version="1.0", replacement="new_method")
def old_method():
    pass
```

---

### Advanced Services

#### EventBus

**Location**: `SYSTEM/advanced_services/event_system.py`

##### `subscribe(event_name: str, callback, priority: int = 0)`
```python
@classmethod
def subscribe(cls, event_name: str, callback, priority: int = 0) -> None
```

**Example**:
```python
from SYSTEM.advanced_services.event_system import EventBus

def on_event(event):
    print(f"Received: {event.data}")

EventBus.subscribe("my_event", on_event, priority=10)
```

##### `publish(event_name: str, data: dict = None, sender: str = None)`
```python
@classmethod
def publish(cls, event_name: str, data: dict = None, sender: str = None) -> None
```

**Example**:
```python
EventBus.publish("my_event", data={"value": 42}, sender="my_feature")
```

##### `unsubscribe(event_name: str, callback)`
```python
@classmethod
def unsubscribe(cls, event_name: str, callback) -> None
```

---

#### AsyncTaskManager

**Location**: `SYSTEM/advanced_services/async_tasks.py`

##### `add_task(task_func, args=(), kwargs=None, callback=None)`
```python
@classmethod
def add_task(cls, task_func, args=(), kwargs=None, callback=None) -> None
```

**Example**:
```python
from SYSTEM.advanced_services.async_tasks import AsyncTaskManager

def heavy_task(data):
    # Long computation
    return result

def on_complete(result):
    print(f"Done: {result}")

AsyncTaskManager.add_task(heavy_task, args=(my_data,), callback=on_complete)
```

---

#### I18nManager

**Location**: `SYSTEM/advanced_services/i18n_manager.py`

##### `load_language(lang_code: str)`
```python
@classmethod
def load_language(cls, lang_code: str) -> None
```

**Example**:
```python
from SYSTEM.advanced_services.i18n_manager import I18nManager
I18nManager.load_language("vi_VN")
```

##### `translate(text: str)` / `_(text: str)`
```python
from SYSTEM.advanced_services.i18n_manager import _

label = _("My Feature")  # Returns translation if available
```

---

#### Profiler

**Location**: `SYSTEM/advanced_services/profiler.py`

##### `@profile` decorator
```python
from SYSTEM.advanced_services.profiler import Profiler

@Profiler.profile
def slow_function():
    # Automatically profiled
    pass
```

##### `start_session(name: str)`
```python
@staticmethod
def start_session(name: str) -> None
```

##### `stop_session(name: str)`
```python
@staticmethod
def stop_session(name: str) -> None
```

---

#### ResourceManager

**Location**: `SYSTEM/advanced_services/resource_manager.py`

##### `cleanup_unused_data(data_type: str = 'ALL')`
```python
@staticmethod
def cleanup_unused_data(data_type: str = 'ALL') -> int
```

**Parameters**:
- `data_type`: One of `'ALL'`, `'MESH'`, `'MATERIAL'`, `'TEXTURE'`, `'IMAGE'`

**Returns**: Number of removed items

**Example**:
```python
from SYSTEM.advanced_services.resource_manager import ResourceManager
count = ResourceManager.cleanup_unused_data('MESH')
print(f"Removed {count} unused meshes")
```

---

## FEATURE Layer

### FeatureBase

**Location**: `FEATURE/feature_base.py`

Abstract base class for all features.

#### Required Attributes

```python
class Feature(FeatureBase):
    FEATURE_ID = "my_feature"        # Required: Unique ID
    FEATURE_NAME = "My Feature"      # Required: Display name
    FEATURE_VERSION = "1.0.0"        # Optional: Version string
    DEPENDENCIES = []                # Optional: List of feature IDs
```

#### Lifecycle Hooks

##### `on_validate()`
```python
@classmethod
def on_validate(cls) -> bool
```
Called before registration. Return `False` to skip feature.

---

##### `on_register()`
```python
@classmethod
def on_register(cls) -> None
```
Called when feature is registered. Register Blender classes here.

---

##### `on_unregister()`
```python
@classmethod
def on_unregister(cls) -> None
```
Called when feature is unregistered. Cleanup here.

---

##### `on_enable()` / `on_disable()`
```python
@classmethod
def on_enable(cls) -> None

@classmethod
def on_disable(cls) -> None
```
Called when feature is enabled/disabled via feature flags.

---

##### `get_api()`
```python
@classmethod
def get_api(cls) -> dict
```
Return dict of public methods for inter-feature communication.

**Example**:
```python
@classmethod
def get_api(cls):
    return {
        "get_data": cls.get_data,
        "process": cls.process
    }
```

---

#### Helper Methods

##### `log(message: str, level: str = 'INFO')`
```python
@staticmethod
def log(message: str, level: str = 'INFO') -> None
```

##### `call_feature(feature_id: str, method: str, *args, **kwargs)`
```python
@staticmethod
def call_feature(feature_id: str, method: str, *args, **kwargs) -> any
```

**Example**:
```python
result = Feature.call_feature("other_feature", "get_data", param1, param2)
```

---

### ModuleRegistry

**Location**: `FEATURE/module_registry.py`

##### `register_feature(feature_class)`
```python
@classmethod
def register_feature(cls, feature_class) -> bool
```

##### `get_feature(feature_id: str)`
```python
@classmethod
def get_feature(cls, feature_id: str) -> FeatureBase | None
```

##### `get_all_features()`
```python
@classmethod
def get_all_features(cls) -> list
```

##### `call(feature_id: str, method_name: str, *args, **kwargs)`
```python
@classmethod
def call(cls, feature_id: str, method_name: str, *args, **kwargs) -> any
```

---

### FeatureDiscovery

**Location**: `FEATURE/auto_discovery.py`

##### `discover_and_register(modules_path: Path)`
```python
@staticmethod
def discover_and_register(modules_path: Path) -> None
```

Scans `modules/` directory and registers all valid features.

---

## CLI Tools

### addon_cli.py

**Location**: `CLI/addon_cli.py`

#### Commands

##### create-feature
```bash
python addon_cli.py create-feature <name> [--title TITLE]
```

**Arguments**:
- `name`: Feature ID (lowercase_with_underscores)
- `--title`: Display name (optional)

**Example**:
```bash
python addon_cli.py create-feature my_tool --title "My Awesome Tool"
```

---

## Type Hints

### Event
```python
class Event:
    name: str
    data: dict
    sender: str
    timestamp: float
```

### LogEntry
```python
{
    'level': str,      # 'DEBUG', 'INFO', 'WARNING', 'ERROR'
    'message': str,
    'category': str
}
```

---

## Constants

### Log Levels
```python
'DEBUG'    # Detailed information for debugging
'INFO'     # General information
'WARNING'  # Warning messages
'ERROR'    # Error messages
```

### Data Types (ResourceManager)
```python
'ALL'      # All data types
'MESH'     # Mesh data
'MATERIAL' # Material data
'TEXTURE'  # Texture data
'IMAGE'    # Image data
```

---

## Error Handling

All framework methods use try-except internally. Errors are logged but don't crash Blender.

**Example**:
```python
try:
    result = ModuleRegistry.call("feature", "method")
except Exception as e:
    log(f"Call failed: {e}", 'ERROR', 'MY_FEATURE')
```

---

## Version History

### v1.0.0 (Current)
- Initial release
- 5-layer architecture
- 22 features (12 base + 10 advanced)
- CLI tools
- Complete documentation
