# Feature Development Guide

A step-by-step tutorial for creating features in the Blender Addon Framework.

---

## Quick Start (5 minutes)

### Method 1: Using CLI (Recommended)

```bash
cd BlenderAddonFramework/CLI
python addon_cli.py create-feature my_tool --title "My Awesome Tool"
```

**Output**:
```
Creating feature 'My Awesome Tool' (my_tool)...
Success! Feature created at: modules/my_tool
Restart Blender to see 'My Awesome Tool' in the Framework tab.
```

Restart Blender → Done! ✅

---

### Method 2: Manual Creation

1. Create folder: `modules/my_tool/`
2. Create `__init__.py`:

```python
from FEATURE.feature_base import FeatureBase
from . import operators, panels

class Feature(FeatureBase):
    FEATURE_ID = "my_tool"
    FEATURE_NAME = "My Awesome Tool"
    FEATURE_VERSION = "1.0.0"
    
    @classmethod
    def on_register(cls):
        operators.register()
        panels.register()
    
    @classmethod
    def on_unregister(cls):
        panels.unregister()
        operators.unregister()
```

3. Create `operators.py`:

```python
import bpy

class MY_TOOL_OT_demo(bpy.types.Operator):
    bl_idname = "my_tool.demo"
    bl_label = "Demo Operator"
    
    def execute(self, context):
        self.report({'INFO'}, "Hello from My Tool!")
        return {'FINISHED'}

classes = (MY_TOOL_OT_demo,)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
```

4. Create `panels.py`:

```python
import bpy

class MY_TOOL_PT_main(bpy.types.Panel):
    bl_label = "My Awesome Tool"
    bl_idname = "MY_TOOL_PT_main"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Framework'
    
    def draw(self, context):
        layout = self.layout
        layout.operator("my_tool.demo")

classes = (MY_TOOL_PT_main,)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
```

5. Restart Blender

---

## Advanced Features

### 1. Using Presets

```python
from SYSTEM.base_services.preset_manager import PresetManager

# Save
data = {"color": [1, 0, 0], "size": 2.5}
PresetManager.save_preset("my_tool", "red_large", data)

# Load
data = PresetManager.load_preset("my_tool", "red_large")

# List
presets = PresetManager.list_presets("my_tool")
```

---

### 2. Inter-Feature Communication

**Feature A** (Provider):
```python
class Feature(FeatureBase):
    FEATURE_ID = "feature_a"
    
    @classmethod
    def get_api(cls):
        return {
            "get_data": cls.get_data,
            "process": cls.process
        }
    
    @classmethod
    def get_data(cls):
        return {"value": 42}
```

**Feature B** (Consumer):
```python
class Feature(FeatureBase):
    FEATURE_ID = "feature_b"
    DEPENDENCIES = ["feature_a"]
    
    @classmethod
    def on_register(cls):
        # Call Feature A
        result = cls.call_feature("feature_a", "get_data")
        print(result)  # {"value": 42}
```

---

### 3. Using Events

**Publisher**:
```python
from SYSTEM.advanced_services.event_system import EventBus

# Publish event
EventBus.publish("uv_unwrapped", data={"object": obj}, sender="uv_tools")
```

**Subscriber**:
```python
from SYSTEM.advanced_services.event_system import EventBus

def on_uv_unwrapped(event):
    print(f"Object {event.data['object']} was unwrapped by {event.sender}")

# Subscribe
EventBus.subscribe("uv_unwrapped", on_uv_unwrapped, priority=10)
```

---

### 4. Async Tasks

```python
from SYSTEM.advanced_services.async_tasks import AsyncTaskManager

def heavy_computation(data):
    # Long-running task
    import time
    time.sleep(5)
    return {"result": "done"}

def on_complete(result):
    print(f"Task finished: {result}")

# Run in background
AsyncTaskManager.add_task(
    heavy_computation,
    args=(my_data,),
    callback=on_complete
)
```

---

### 5. Feature Flags

```python
from SYSTEM.base_services.feature_flags import is_feature_enabled

class Feature(FeatureBase):
    @classmethod
    def on_register(cls):
        if not is_feature_enabled("my_tool"):
            cls.log("Feature disabled by user", 'INFO')
            return
        
        # Normal registration
        operators.register()
```

---

### 6. Logging

```python
from AUDIT.logger import log

class Feature(FeatureBase):
    @classmethod
    def on_register(cls):
        log("Registering My Tool...", 'INFO', 'MY_TOOL')
        log("Debug info", 'DEBUG', 'MY_TOOL')
        log("Warning!", 'WARNING', 'MY_TOOL')
        log("Error occurred", 'ERROR', 'MY_TOOL')
```

---

### 7. Internationalization (i18n)

**1. Create translation file**: `I18N/vi_VN.json`
```json
{
    "My Awesome Tool": "Công Cụ Tuyệt Vời",
    "Demo Operator": "Thao Tác Demo"
}
```

**2. Use in code**:
```python
from SYSTEM.advanced_services.i18n_manager import _

class MY_TOOL_PT_main(bpy.types.Panel):
    bl_label = _("My Awesome Tool")
    
    def draw(self, context):
        layout = self.layout
        layout.operator("my_tool.demo", text=_("Demo Operator"))
```

---

### 8. Performance Profiling

```python
from SYSTEM.advanced_services.profiler import Profiler

@Profiler.profile
def slow_function():
    # This will be automatically profiled
    pass

# Manual profiling
Profiler.start_session("my_operation")
# ... do work ...
Profiler.stop_session("my_operation")
```

---

## Best Practices

### 1. Naming Conventions

```python
# Feature ID: lowercase_with_underscores
FEATURE_ID = "my_awesome_tool"

# Operator ID: feature_id.action
bl_idname = "my_awesome_tool.do_something"

# Panel ID: FEATURE_ID_PT_name (uppercase)
bl_idname = "MY_AWESOME_TOOL_PT_main_panel"

# Class names: FEATURE_ID_TYPE_name (uppercase)
class MY_AWESOME_TOOL_OT_do_something(bpy.types.Operator):
    pass
```

---

### 2. File Organization

```
modules/my_tool/
├── __init__.py          # Feature class
├── operators.py         # All operators
├── panels.py            # All panels
├── properties.py        # PropertyGroups
├── utils.py             # Helper functions
├── presets/             # Default presets
│   └── default.json
└── tests/               # Unit tests
    └── test_operators.py
```

---

### 3. Error Handling

```python
class MY_TOOL_OT_risky(bpy.types.Operator):
    def execute(self, context):
        try:
            # Risky operation
            result = do_something_dangerous()
            return {'FINISHED'}
        except Exception as e:
            log(f"Operation failed: {e}", 'ERROR', 'MY_TOOL')
            self.report({'ERROR'}, str(e))
            return {'CANCELLED'}
```

---

### 4. Dependencies

```python
class Feature(FeatureBase):
    FEATURE_ID = "advanced_tool"
    DEPENDENCIES = ["uv_tools", "material_manager"]
    
    @classmethod
    def on_validate(cls):
        # Check if dependencies are available
        from FEATURE.module_registry import ModuleRegistry
        for dep in cls.DEPENDENCIES:
            if not ModuleRegistry.get_feature(dep):
                log(f"Missing dependency: {dep}", 'ERROR', 'ADVANCED_TOOL')
                return False
        return True
```

---

### 5. Icon Usage

**IMPORTANT**: Always use the `Icons` class from `CORE.icons` instead of hardcoded icon strings.

#### Import Icons Class

```python
from CORE.icons import Icons
```

#### Available Icon Categories

```python
# UI/System Icons
Icons.UI_PREFERENCES   # 'PREFERENCES'
Icons.UI_SETTINGS      # 'SETTINGS' 
Icons.UI_MODIFIER      # 'MODIFIER'
Icons.UI_EXPERIMENTAL  # 'EXPERIMENTAL'

# Feature Icons
Icons.FEATURE_DEFAULT  # 'PLUGIN'
Icons.FEATURE_UV       # 'UV'
Icons.FEATURE_MAT      # 'MATERIAL'

# Action Icons
Icons.ACTION_PLAY      # 'PLAY'
Icons.ACTION_PAUSE     # 'PAUSE'
Icons.ACTION_TRASH     # 'TRASH'
Icons.ACTION_SAVE      # 'FILE_TICK'

# Status Icons  
Icons.STATUS_INFO      # 'INFO'
Icons.STATUS_WARNING   # 'ERROR'
Icons.STATUS_ERROR     # 'CANCEL'

# File Icons
Icons.FILE_TEXT        # 'FILE_TEXT'
Icons.FILE_REFRESH     # 'FILE_REFRESH'

# See CORE/icons.py for complete list (40+ icons)
```

#### Usage in Panels

```python
import bpy
from CORE.icons import Icons

class MY_TOOL_PT_main(bpy.types.Panel):
    def draw(self, context):
        layout = self.layout
        
        # ✅ CORRECT: Use Icons class
        layout.label(text="Welcome", icon=Icons.FEATURE_DEFAULT)
        layout.operator("my_tool.demo", icon=Icons.ACTION_PLAY)
        
        # ❌ WRONG: Hardcoded strings (will be flagged by audit)
        # layout.label(text="Welcome", icon='PLUGIN')
```

#### Usage in Operators

```python
class MY_TOOL_OT_demo(bpy.types.Operator):
    bl_idname = "my_tool.demo"
    bl_label = "Demo"
    
    def execute(self, context):
        # Icons can be used in reports
        self.report({'INFO'}, "Operation complete")
        return {'FINISHED'}
```

#### Why Use Icons Class?

1. **Type Safety**: Autocomplete in IDEs
2. **Consistency**: Single source of truth
3. **Validation**: Audit system detects hardcoded icons
4. **Maintenance**: Easy to update if Blender changes icon names

---

### 6. Testing

**Run all tests (outside Blender)**:
```bash
python run_tests.py
```

**Create tests for your feature** in `TESTS/test_my_tool.py`:

```python
import sys
from pathlib import Path
from unittest.mock import MagicMock

# Mock bpy before imports
if 'bpy' not in sys.modules:
    sys.modules['bpy'] = MagicMock()

import pytest
from FEATURE.module_registry import ModuleRegistry
from SYSTEM.advanced_services.event_system import EventBus


class TestMyTool:
    def setup_method(self):
        ModuleRegistry.clear()
        EventBus.clear()
        
        from modules.my_tool import Feature
        Feature._is_enabled = False
        self.Feature = Feature
    
    def test_on_register_enables_feature(self):
        self.Feature.on_register()
        assert self.Feature._is_enabled is True
    
    def test_api_method_works(self):
        self.Feature.on_register()
        result = self.Feature.my_method("test")
        assert result == "Result: test"
```

**Property-based testing with Hypothesis**:
```python
from hypothesis import given, strategies as st, settings

class TestMyToolProperties:
    @given(st.text(min_size=1))
    @settings(max_examples=100)
    def test_method_handles_any_string(self, text):
        result = self.Feature.my_method(text)
        assert text in result
```

---

## Common Patterns

### Pattern 1: Settings Panel

```python
class MY_TOOL_PT_settings(bpy.types.Panel):
    bl_label = "Settings"
    bl_parent_id = "MY_TOOL_PT_main"
    
    def draw(self, context):
        layout = self.layout
        
        # Use feature flags
        from SYSTEM.base_services.feature_flags import FeatureFlagManager
        flags = FeatureFlagManager.get_instance()
        
        layout.prop(flags, "enable_auto_save")
```

---

### Pattern 2: Modal Operator

```python
class MY_TOOL_OT_modal(bpy.types.Operator):
    bl_idname = "my_tool.modal_op"
    bl_label = "Modal Operation"
    
    _timer = None
    
    def modal(self, context, event):
        if event.type == 'ESC':
            return self.cancel(context)
        
        if event.type == 'TIMER':
            # Do work
            pass
        
        return {'RUNNING_MODAL'}
    
    def invoke(self, context, event):
        self._timer = context.window_manager.event_timer_add(0.1, window=context.window)
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}
    
    def cancel(self, context):
        context.window_manager.event_timer_remove(self._timer)
        return {'CANCELLED'}
```

---

## Debugging

### View Logs

1. Open Blender
2. Sidebar (N) → Framework → Framework Debug
3. View recent logs
4. Click "Clear Logs" to reset

### Console Debugging

```python
from AUDIT.logger import log

log("Debug message", 'DEBUG', 'MY_TOOL')
# Check Blender console (Window → Toggle System Console on Windows)
```

---

## Deployment

### 1. Test Your Feature

- Test all operators
- Check for errors in debug panel
- Verify presets save/load correctly

### 2. Document Your Feature

Create `modules/my_tool/README.md`:
```markdown
# My Awesome Tool

## Description
Brief description of what this feature does.

## Usage
1. Open sidebar
2. Click "Demo Operator"
3. ...

## Settings
- Option 1: Description
- Option 2: Description
```

### 3. Share Your Feature

Users can copy your `modules/my_tool/` folder into their framework installation.

---

## Troubleshooting

### Feature Not Appearing

1. Check debug panel for errors
2. Verify `FEATURE_ID` is unique
3. Ensure `__init__.py` has `Feature` class
4. Restart Blender

### Import Errors

```python
# ❌ Wrong
from CORE.icons import Icons  # May cause circular import

# ✅ Correct
def draw(self, context):
    from CORE.icons import Icons  # Lazy import
```

### Registration Errors

```python
# Always use try-except
def register():
    try:
        for cls in classes:
            bpy.utils.register_class(cls)
    except Exception as e:
        log(f"Registration failed: {e}", 'ERROR', 'MY_TOOL')
```

---

## Next Steps

- Read [API Reference](API_REFERENCE.md)
- Explore example features in `modules/`
- Join the community Discord
- Contribute to the framework!
