---
description: Create a new feature module with full framework integration
---

# Create New Feature Module

Complete guide to creating a feature module for the Blender Addon Framework.

## Prerequisites

- Framework installed and working in Blender
- Basic Python knowledge
- Understanding of Blender operators/panels

## Method 1: Using CLI (Recommended)

```bash
cd CLI
python addon_cli.py create-feature <feature_id> --title "<Feature Title>"
```

**Example:**
```bash
python addon_cli.py create-feature advanced_tools --title "Advanced Tools"
```

This creates:
```
modules/advanced_tools/
├── __init__.py    # Feature class with lifecycle hooks
├── operators.py   # Blender operators
└── panels.py      # UI panels
```

## Method 2: Manual Creation

### Step 1: Create Feature Directory

```
modules/my_feature/
├── __init__.py
├── operators.py
└── panels.py
```

### Step 2: Create Feature Class (`__init__.py`)

```python
"""
My Feature - Description of what it does
"""
from __future__ import annotations
from typing import Any, ClassVar

from FEATURE.feature_base import FeatureBase
from SYSTEM.advanced_services.event_system import EventBus


class Feature(FeatureBase):
    """My Feature implementation."""
    
    # =========================================================================
    # REQUIRED METADATA
    # =========================================================================
    FEATURE_ID: ClassVar[str] = "my_feature"  # Must match folder name
    FEATURE_NAME: ClassVar[str] = "My Feature"
    FEATURE_VERSION: ClassVar[str] = "1.0.0"
    
    # =========================================================================
    # DEPENDENCIES (Optional)
    # List feature IDs that must load before this feature
    # =========================================================================
    DEPENDENCIES: ClassVar[list[str]] = []  # e.g., ["example_counter"]
    
    # =========================================================================
    # INTERNAL STATE
    # =========================================================================
    _is_enabled: ClassVar[bool] = False
    
    # =========================================================================
    # LIFECYCLE HOOKS
    # =========================================================================
    
    @classmethod
    def on_validate(cls) -> bool:
        """
        Called before registration. Return False to skip this feature.
        Use for checking optional dependencies.
        """
        cls.log("Validating my_feature...", 'DEBUG')
        return True
    
    @classmethod
    def on_register(cls) -> None:
        """
        Called when feature is registered.
        Register Blender classes and initialize state here.
        """
        cls.log("Registering my_feature", 'INFO')
        cls._is_enabled = True
        
        # Register Blender classes
        from . import operators, panels
        operators.register()
        panels.register()
        
        # Subscribe to events (optional)
        EventBus.subscribe("some_event", cls._on_some_event)
        
        # Notify other features
        EventBus.publish(
            "feature_registered",
            data={"feature_id": cls.FEATURE_ID},
            sender=cls.FEATURE_ID
        )
    
    @classmethod
    def on_unregister(cls) -> None:
        """
        Called when feature is unregistered.
        Cleanup resources and unregister Blender classes.
        """
        cls.log("Unregistering my_feature", 'INFO')
        cls._is_enabled = False
        
        # Unsubscribe from events
        EventBus.unsubscribe("some_event", cls._on_some_event)
        
        # Unregister Blender classes
        from . import operators, panels
        panels.unregister()
        operators.unregister()
    
    @classmethod
    def on_enable(cls) -> None:
        """Called when feature is enabled via feature flags."""
        cls.log("Enabling my_feature", 'INFO')
        cls._is_enabled = True
    
    @classmethod
    def on_disable(cls) -> None:
        """Called when feature is disabled via feature flags."""
        cls.log("Disabling my_feature", 'INFO')
        cls._is_enabled = False
    
    # =========================================================================
    # PUBLIC API
    # Methods exposed to other features via get_api()
    # =========================================================================
    
    @classmethod
    def get_api(cls) -> dict[str, Any]:
        """
        Return methods that other features can call.
        
        Usage by other features:
            result = FeatureBase.call_feature("my_feature", "my_method", arg1)
        """
        return {
            "my_method": cls.my_method,
            "is_enabled": cls.is_feature_enabled,
        }
    
    # =========================================================================
    # FEATURE METHODS
    # =========================================================================
    
    @classmethod
    def my_method(cls, param: str) -> str:
        """Example method exposed via API."""
        if not cls._is_enabled:
            cls.log("Feature is disabled", 'WARNING')
            return ""
        return f"Result: {param}"
    
    @classmethod
    def is_feature_enabled(cls) -> bool:
        """Check if feature is enabled."""
        return cls._is_enabled
    
    # =========================================================================
    # EVENT HANDLERS
    # =========================================================================
    
    @classmethod
    def _on_some_event(cls, event) -> None:
        """Handle events from EventBus."""
        if not cls._is_enabled:
            return
        cls.log(f"Received event: {event.name}", 'DEBUG')
```

### Step 3: Create Operators (`operators.py`)

```python
import bpy
from AUDIT.logger import log


class MY_FEATURE_OT_action(bpy.types.Operator):
    """Operator description"""
    bl_idname = "my_feature.action"
    bl_label = "Do Action"
    bl_options = {'REGISTER', 'UNDO'}
    
    def execute(self, context):
        log("Action executed", 'INFO', 'MY_FEATURE')
        self.report({'INFO'}, "Action completed")
        return {'FINISHED'}


classes = [
    MY_FEATURE_OT_action,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
```

### Step 4: Create Panels (`panels.py`)

```python
import bpy
from CORE.icons import Icons


class MY_FEATURE_PT_main(bpy.types.Panel):
    """Main panel for My Feature"""
    bl_label = "My Feature"
    bl_idname = "MY_FEATURE_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Framework"
    
    def draw(self, context):
        layout = self.layout
        
        # Use Icons class for all icons
        layout.label(text="My Feature", icon=Icons.FEATURE_DEFAULT)
        layout.operator("my_feature.action", icon=Icons.ACTION_PLAY)


classes = [
    MY_FEATURE_PT_main,
]


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
```

## Inter-Feature Communication

### Using call_feature()

```python
# Call another feature's API
result = cls.call_feature("example_counter", "get_count")
cls.call_feature("example_counter", "increment", 5)
```

### Using EventBus

```python
from SYSTEM.advanced_services.event_system import EventBus

# Subscribe to events
EventBus.subscribe("counter_changed", cls._on_counter_changed, priority=10)

# Publish events
EventBus.publish("my_event", data={"key": "value"}, sender=cls.FEATURE_ID)

# Unsubscribe (important in on_unregister!)
EventBus.unsubscribe("counter_changed", cls._on_counter_changed)
```

## Testing Your Feature

1. **Restart Blender** (or use Hot-Reload)
2. **Check sidebar** (N key) → Framework tab
3. **Run audit**: Framework Debug panel → "Run Full Audit"
4. **Check logs**: Framework Debug panel → View logs

## Verification Checklist

- [ ] Feature appears in Blender UI
- [ ] All operators work correctly
- [ ] No console errors
- [ ] Audit passes with no issues
- [ ] Dependencies declared if needed
- [ ] Events properly subscribed/unsubscribed
- [ ] Uses `Icons` class (no hardcoded icons)
- [ ] Uses `log()` (no print statements)

## Example Features

Study these for reference:
- `modules/example_counter/` - Basic feature with API
- `modules/example_listener/` - Feature with dependencies and EventBus

## Troubleshooting

See [debug.md](debug.md) for common issues.
