# Architecture Guide

## Overview

The Blender Addon Framework uses a **5-layer architecture** designed for maximum modularity, safety, and scalability.

---

## Design Principles

### 1. Separation of Concerns
- **Framework Code** (Layers 1-4): Fixed, tested, production-ready
- **User Code** (Layer 5): Flexible, customizable, hot-swappable

### 2. Fail-Safe Design
- Features fail independently
- Core layer always loads
- Errors are logged, not crashed

### 3. Zero-Configuration
- Auto-discovery of features
- Convention over configuration
- Sensible defaults

---

## Layer Breakdown

### Layer 1: CORE (Foundation)

**Purpose**: Minimal, bulletproof entry point

**Files**:
- `__init__.py` - Blender addon entry point
- `addon_manager.py` - Lifecycle orchestrator
- `core_ui.py` - Status panel
- `icons.py` - Centralized icon management

**Responsibilities**:
- Safe registration/unregistration
- Layer initialization order
- Global state management

**Key Pattern**: Singleton AddonManager

```python
class AddonManager:
    _instance = None
    
    def startup(self):
        # 1. Audit Layer
        # 2. System Services
        # 3. Feature Discovery
```

---

### Layer 2: AUDIT (Always-On Monitoring)

**Purpose**: Observability and debugging

**Files**:
- `logger.py` - Centralized logging
- `health_check.py` - Dependency validation
- `feature_auditor.py` - Structure validation
- `debug_panel.py` - In-Blender UI

**Responsibilities**:
- Log all framework events
- Validate feature integrity
- Detect circular dependencies
- Provide debugging interface

**Key Pattern**: Singleton Logger

```python
from AUDIT.logger import log
log("Message", 'INFO', 'CATEGORY')
```

---

### Layer 3: SYSTEM (Shared Services)

**Purpose**: Reusable infrastructure for features

#### Base Services (5)
1. **Feature Flags** - Runtime enable/disable
2. **Preset Manager** - JSON save/load
3. **API Versioning** - Backward compatibility
4. **Migration Manager** - Auto-upgrade
5. **Transaction Manager** - Undo/redo

#### Advanced Services (10)
1. **Event System** - Pub/Sub pattern
2. **Async Tasks** - Background processing
3. **Settings** - Addon Preferences
4. **i18n** - Internationalization
5. **Cloud Sync** - Update checker
6. **Profiler** - Performance measurement
7. **Resource Manager** - Memory cleanup
8. **Security** - Code validation
9. **Dependency Versioning** - Semantic versioning
10. **Test Framework** - Unit testing

**Key Pattern**: Static utility classes

```python
from SYSTEM.base_services.preset_manager import PresetManager
PresetManager.save_preset("feature_id", "preset_name", data)
```

---

### Layer 4: FEATURE (Framework Interface)

**Purpose**: Bridge between framework and user code

**Files**:
- `feature_base.py` - Abstract base class
- `module_registry.py` - Feature registry
- `auto_discovery.py` - Module scanner

**Responsibilities**:
- Define feature interface
- Manage feature lifecycle
- Enable inter-feature communication
- Auto-discover user modules

**Key Pattern**: Abstract Base Class

```python
class FeatureBase:
    FEATURE_ID = None
    FEATURE_NAME = None
    
    @classmethod
    def on_register(cls):
        pass
```

---

### Layer 5: USER MODULES (Your Code)

**Purpose**: Actual addon functionality

**Structure**:
```
modules/
├── my_feature/
│   ├── __init__.py      # Feature class
│   ├── operators.py     # Blender operators
│   ├── panels.py        # UI panels
│   └── utils.py         # Helper functions
```

**Responsibilities**:
- Implement business logic
- Register Blender classes
- Expose public API

**Key Pattern**: Feature class

```python
from FEATURE.feature_base import FeatureBase

class Feature(FeatureBase):
    FEATURE_ID = "my_feature"
    FEATURE_NAME = "My Feature"
    
    @classmethod
    def on_register(cls):
        from . import operators, panels
        operators.register()
        panels.register()
```

---

## Data Flow

### Startup Sequence

```
1. Blender loads __init__.py
   ↓
2. AddonManager.startup()
   ↓
3. Initialize Audit Layer
   - Register debug_panel
   - Start logging
   ↓
4. Initialize System Services
   - Load feature flags
   - Initialize settings
   - Start async processor
   ↓
5. Discover Features
   - Scan modules/ directory
   - Validate structure
   - Resolve dependencies
   - Register features
   ↓
6. Framework Ready ✅
```

### Feature Communication

```
Feature A                    ModuleRegistry                    Feature B
   |                               |                               |
   |--call("feature_b", "method")→|                               |
   |                               |--lookup API---------------→  |
   |                               |                               |
   |                               |←-return result---------------|
   |←-return result----------------|                               |
```

---

## Import Safety

### Rules

1. **No circular imports** at module level
2. **Lazy imports** for cross-layer dependencies
3. **Top-level imports** only for `bpy` and stdlib

### Example (Correct)

```python
# ✅ GOOD: Lazy import
def draw(self, context):
    from CORE.icons import Icons
    layout.label(icon=Icons.STATUS_ACTIVE)
```

### Example (Incorrect)

```python
# ❌ BAD: Top-level cross-layer import
from CORE.icons import Icons  # May cause circular import

def draw(self, context):
    layout.label(icon=Icons.STATUS_ACTIVE)
```

---

## Extension Points

### Adding a New System Service

1. Create `SYSTEM/base_services/my_service.py`
2. Implement as static class or singleton
3. Import in `addon_manager.py`
4. Initialize in `startup()`

### Adding a New Feature

1. Use CLI: `python CLI/addon_cli.py create-feature my_feature`
2. Implement `Feature` class in `modules/my_feature/__init__.py`
3. Restart Blender (auto-discovery handles the rest)

---

## Performance Considerations

### Startup Time
- Lazy loading of services
- Deferred feature initialization
- Async discovery (future)

### Memory Usage
- Resource manager for cleanup
- Weak references where appropriate
- Garbage collection hints

### Runtime Performance
- Event system uses priority queues
- Registry uses hash maps (O(1) lookup)
- Profiler for bottleneck detection

---

## Security Model

### Code Validation
- Static analysis of user modules
- Restricted imports (configurable)
- Sandboxing (basic)

### Data Integrity
- Schema validation for presets
- Checksum verification
- Migration scripts for upgrades

---

## Testing Strategy

### Unit Tests
- Each layer has dedicated tests
- 85%+ coverage target
- Mock Blender API where needed

### Integration Tests
- Full startup/shutdown cycle
- Feature discovery
- Inter-feature communication

### Performance Tests
- Startup time benchmarks
- Memory usage profiling
- Event throughput

---

## Future Enhancements

### v1.1
- Hot-reload (no Blender restart)
- Visual dependency graph
- Web dashboard

### v2.0
- Multi-addon orchestration
- Distributed features
- Plugin marketplace

---

## Glossary

- **Feature**: A self-contained module in `modules/`
- **Service**: A shared utility in `SYSTEM/`
- **Layer**: A horizontal slice of the architecture
- **Registry**: Central catalog of features
- **Audit**: Monitoring and validation system
