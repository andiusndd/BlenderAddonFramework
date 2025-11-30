# Getting Started Tutorial

**Welcome, Developer!** This tutorial will guide you through building your first addon with the Blender Addon Framework.

---

## Prerequisites

- **Blender 3.6+** installed
- **Python knowledge** (intermediate level)
- **Text editor** or IDE (VS Code recommended)
- **Basic Blender API** understanding (helpful but not required)

---

## Tutorial 1: Your First Feature (15 minutes)

### Step 1: Install the Framework

1. Download `BlenderAddonFramework_v1.0.0.zip`
2. Open Blender → Edit → Preferences → Add-ons
3. Click "Install..." → Select the zip
4. Enable "Development: Blender Addon Framework"
5. Press `N` in 3D View → See "Framework" tab

**Expected Result**: You should see:
- Framework Core panel (Status: Active)
- UV Tools panel
- Material Manager panel
- Framework Debug panel

---

### Step 2: Create Your First Feature

Open terminal in the framework directory:

```bash
cd BlenderAddonFramework/CLI
python addon_cli.py create-feature hello_world --title "Hello World"
```

**What this does**:
- Creates `modules/hello_world/` folder
- Generates `__init__.py`, `operators.py`, `panels.py`
- Sets up basic structure

**Files created**:
```
modules/hello_world/
├── __init__.py      # Feature class
├── operators.py     # Blender operators
└── panels.py        # UI panels
```

---

### Step 3: Restart Blender

1. Save your work
2. Restart Blender
3. Open sidebar (N key)
4. Look for "Hello World" panel

**Expected Result**: New panel appears with "Demo Operator" button.

---

### Step 4: Customize Your Feature

Open `modules/hello_world/operators.py`:

**Before**:
```python
def execute(self, context):
    self.report({'INFO'}, "Hello from Hello World!")
    return {'FINISHED'}
```

**After**:
```python
def execute(self, context):
    # Get selected objects
    selected = context.selected_objects
    
    if not selected:
        self.report({'WARNING'}, "No objects selected!")
        return {'CANCELLED'}
    
    # Do something with them
    for obj in selected:
        obj.location.z += 1.0  # Move up 1 unit
    
    self.report({'INFO'}, f"Moved {len(selected)} objects up!")
    return {'FINISHED'}
```

**Restart Blender** → Select objects → Click button → Objects move up!

---

### Step 5: Add a Property

Edit `modules/hello_world/operators.py`:

```python
class HELLO_WORLD_OT_demo(bpy.types.Operator):
    bl_idname = "hello_world.demo_operator"
    bl_label = "Demo Operator"
    
    # Add property
    move_amount: bpy.props.FloatProperty(
        name="Move Amount",
        default=1.0,
        min=-10.0,
        max=10.0
    )
    
    def execute(self, context):
        selected = context.selected_objects
        
        if not selected:
            self.report({'WARNING'}, "No objects selected!")
            return {'CANCELLED'}
        
        for obj in selected:
            obj.location.z += self.move_amount  # Use property
        
        self.report({'INFO'}, f"Moved {len(selected)} objects by {self.move_amount}!")
        return {'FINISHED'}
```

Edit `modules/hello_world/panels.py`:

```python
def draw(self, context):
    layout = self.layout
    layout.label(text="Welcome to Hello World")
    
    # Add property to UI
    op = layout.operator("hello_world.demo_operator")
    # Properties appear in operator popup automatically
```

**Restart** → Click button → Popup appears with "Move Amount" slider!

---

## Tutorial 2: Using Framework Services (20 minutes)

### Using the Logger

Edit `modules/hello_world/__init__.py`:

```python
from FEATURE.feature_base import FeatureBase
from AUDIT.logger import log

class Feature(FeatureBase):
    FEATURE_ID = "hello_world"
    FEATURE_NAME = "Hello World"
    
    @classmethod
    def on_register(cls):
        log("Hello World feature starting up!", 'INFO', 'HELLO_WORLD')
        operators.register()
        panels.register()
        log("Hello World ready!", 'INFO', 'HELLO_WORLD')
```

**Restart** → Check Debug Panel → See your logs!

---

### Using Presets

Edit `modules/hello_world/operators.py`:

```python
from SYSTEM.base_services.preset_manager import PresetManager

class HELLO_WORLD_OT_save_preset(bpy.types.Operator):
    bl_idname = "hello_world.save_preset"
    bl_label = "Save Preset"
    
    preset_name: bpy.props.StringProperty(name="Preset Name")
    
    def execute(self, context):
        # Save current settings
        data = {
            "move_amount": 1.0,
            "some_setting": "value"
        }
        
        PresetManager.save_preset("hello_world", self.preset_name, data)
        self.report({'INFO'}, f"Saved preset: {self.preset_name}")
        return {'FINISHED'}
    
    def invoke(self, context, event):
        return context.window_manager.invoke_props_dialog(self)

class HELLO_WORLD_OT_load_preset(bpy.types.Operator):
    bl_idname = "hello_world.load_preset"
    bl_label = "Load Preset"
    
    def execute(self, context):
        # List available presets
        presets = PresetManager.list_presets("hello_world")
        
        if not presets:
            self.report({'INFO'}, "No presets found")
            return {'CANCELLED'}
        
        # Load first preset
        data = PresetManager.load_preset("hello_world", presets[0])
        self.report({'INFO'}, f"Loaded: {data}")
        return {'FINISHED'}

# Don't forget to add to classes tuple!
classes = (
    HELLO_WORLD_OT_demo,
    HELLO_WORLD_OT_save_preset,
    HELLO_WORLD_OT_load_preset,
)
```

Add buttons to panel:

```python
def draw(self, context):
    layout = self.layout
    layout.operator("hello_world.demo_operator")
    layout.separator()
    layout.operator("hello_world.save_preset")
    layout.operator("hello_world.load_preset")
```

**Restart** → Save/Load presets → Check `PRESETS/hello_world/` folder!

---

### Using Events

**Feature A** (Publisher):

```python
from SYSTEM.advanced_services.event_system import EventBus

class HELLO_WORLD_OT_demo(bpy.types.Operator):
    def execute(self, context):
        # Do work
        for obj in context.selected_objects:
            obj.location.z += 1.0
        
        # Publish event
        EventBus.publish(
            "objects_moved",
            data={"count": len(context.selected_objects)},
            sender="hello_world"
        )
        
        return {'FINISHED'}
```

**Feature B** (Subscriber) - Create new feature:

```python
from SYSTEM.advanced_services.event_system import EventBus
from AUDIT.logger import log

class Feature(FeatureBase):
    FEATURE_ID = "event_listener"
    
    @classmethod
    def on_register(cls):
        # Subscribe to event
        EventBus.subscribe("objects_moved", cls.on_objects_moved)
    
    @classmethod
    def on_objects_moved(cls, event):
        log(f"Detected: {event.data['count']} objects moved by {event.sender}", 'INFO', 'LISTENER')
```

**Restart** → Move objects → Check Debug Panel → See listener's log!

---

## Tutorial 3: Building for Distribution (10 minutes)

### Step 1: Clean Up

1. Remove example features:
   ```bash
   rm -rf modules/example_uv_tools
   rm -rf modules/example_materials
   ```

2. Keep only your features:
   ```
   modules/
   └── hello_world/
   ```

---

### Step 2: Update Metadata

Edit `__init__.py` (root):

```python
bl_info = {
    "name": "My Awesome Addon",  # Change this
    "author": "Your Name",        # Change this
    "version": (1, 0, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Framework",
    "description": "My custom tools built with Framework",
    "category": "3D View",
}
```

---

### Step 3: Build Release

```bash
python build_release.py
```

**Output**:
```
dist/
├── BlenderAddonFramework_v1.0.0.zip
├── BlenderAddonFramework_v1.0.0.zip.sha256
└── RELEASE_NOTES.md
```

---

### Step 4: Test Installation

1. Uninstall current version from Blender
2. Install `dist/BlenderAddonFramework_v1.0.0.zip`
3. Enable addon
4. Test all features

---

### Step 5: Distribute

**Option 1: Direct Distribution**
- Share the .zip file
- Users install via Blender preferences

**Option 2: GitHub Release**
- Upload to GitHub
- Create release with .zip attachment
- Users download from releases page

**Option 3: Blender Market**
- Package according to their guidelines
- Submit for review
- Sell commercially (MIT license allows this!)

---

## Tutorial 4: Advanced Patterns (15 minutes)

### Pattern 1: Inter-Feature Communication

**Feature A** exposes API:

```python
class Feature(FeatureBase):
    FEATURE_ID = "data_provider"
    
    @classmethod
    def get_api(cls):
        return {
            "get_data": cls.get_data,
            "process": cls.process
        }
    
    @classmethod
    def get_data(cls):
        return {"value": 42, "name": "Test"}
    
    @classmethod
    def process(cls, data):
        return data * 2
```

**Feature B** calls it:

```python
class Feature(FeatureBase):
    FEATURE_ID = "data_consumer"
    DEPENDENCIES = ["data_provider"]  # Declare dependency
    
    @classmethod
    def on_register(cls):
        # Call other feature
        result = cls.call_feature("data_provider", "get_data")
        log(f"Got data: {result}", 'INFO', 'CONSUMER')
```

---

### Pattern 2: Async Heavy Tasks

```python
from SYSTEM.advanced_services.async_tasks import AsyncTaskManager

class HELLO_WORLD_OT_heavy_task(bpy.types.Operator):
    bl_idname = "hello_world.heavy_task"
    bl_label = "Heavy Task"
    
    def execute(self, context):
        # Start async task
        AsyncTaskManager.add_task(
            self.do_heavy_work,
            args=(context.selected_objects,),
            callback=self.on_complete
        )
        
        self.report({'INFO'}, "Task started in background...")
        return {'FINISHED'}
    
    @staticmethod
    def do_heavy_work(objects):
        import time
        time.sleep(5)  # Simulate heavy work
        return f"Processed {len(objects)} objects"
    
    @staticmethod
    def on_complete(result):
        log(f"Task complete: {result}", 'INFO', 'HELLO_WORLD')
```

**UI doesn't freeze** during the 5-second task!

---

### Pattern 3: Feature Flags

```python
from SYSTEM.base_services.feature_flags import is_feature_enabled

class Feature(FeatureBase):
    @classmethod
    def on_register(cls):
        if not is_feature_enabled("hello_world"):
            log("Feature disabled by user", 'INFO', 'HELLO_WORLD')
            return  # Skip registration
        
        # Normal registration
        operators.register()
        panels.register()
```

Users can disable your feature without uninstalling!

---

## Next Steps

### Learn More
- Read [Architecture Guide](DOCS/ARCHITECTURE.md)
- Study [API Reference](DOCS/API_REFERENCE.md)
- Check [FAQ](DOCS/FAQ.md)

### Explore Examples
- `modules/example_uv_tools/` - Simple feature
- `modules/example_materials/` - Preset usage

### Join Community
- GitHub Discussions
- Discord server
- Submit issues/PRs

---

## Common Mistakes to Avoid

### ❌ Mistake 1: Circular Imports
```python
# DON'T do this in panels.py
from . import Feature  # Circular!
```

**Solution**: Use Registry or lazy import.

---

### ❌ Mistake 2: Modifying Framework Code
```python
# DON'T edit files in CORE/, AUDIT/, SYSTEM/, FEATURE/
```

**Solution**: Only modify `modules/` folder.

---

### ❌ Mistake 3: Forgetting to Restart
After code changes, **always restart Blender**!

---

### ❌ Mistake 4: Not Using Logging
```python
# DON'T use print()
print("Debug message")

# DO use log()
log("Debug message", 'DEBUG', 'MY_FEATURE')
```

---

## Troubleshooting

**Problem**: Feature doesn't appear
- Check Debug Panel for errors
- Verify `FEATURE_ID` is unique
- Ensure `Feature` class exists in `__init__.py`
- Restart Blender

**Problem**: Import errors
- Use lazy imports for cross-layer dependencies
- Check `IMPORT_SAFETY.md`

**Problem**: Operator doesn't work
- Check console for errors
- Verify `bl_idname` format
- Ensure operator is in `classes` tuple

---

## Congratulations! 🎉

You've learned how to:
- ✅ Create features with CLI
- ✅ Use framework services (Logging, Presets, Events)
- ✅ Build and distribute your addon
- ✅ Apply advanced patterns

**You're now ready to build production-ready Blender addons!**

---

## Resources

- **Documentation**: `DOCS/` folder
- **Examples**: `modules/example_*/`
- **CLI Help**: `python addon_cli.py --help`
- **Support**: GitHub Issues

Happy coding! 🚀
