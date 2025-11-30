import os
from pathlib import Path

def generate(feature_id, feature_title=None):
    """
    Generate a new feature structure
    """
    if not feature_title:
        feature_title = feature_id.replace("_", " ").title()
        
    # Determine paths
    root_path = Path(__file__).parent.parent.parent
    modules_path = root_path / "modules"
    feature_path = modules_path / feature_id
    
    if feature_path.exists():
        print(f"Error: Feature '{feature_id}' already exists at {feature_path}")
        return
        
    print(f"Creating feature '{feature_title}' ({feature_id})...")
    
    try:
        feature_path.mkdir(parents=True)
        
        # 1. Create __init__.py
        create_init_file(feature_path, feature_id, feature_title)
        
        # 2. Create operators.py
        create_operators_file(feature_path, feature_id, feature_title)
        
        # 3. Create panels.py
        create_panels_file(feature_path, feature_id, feature_title)
        
        print(f"Success! Feature created at: {feature_path}")
        print(f"Restart Blender to see '{feature_title}' in the Framework tab.")
        
    except Exception as e:
        print(f"Error creating feature: {e}")

def create_init_file(path, fid, title):
    content = f'''import bpy
from FEATURE.feature_base import FeatureBase
from . import operators, panels

class Feature(FeatureBase):
    """
    {title} Feature
    """
    
    FEATURE_ID = "{fid}"
    FEATURE_NAME = "{title}"
    FEATURE_VERSION = "1.0.0"
    
    @classmethod
    def on_register(cls):
        cls.log("Registering {title}...")
        operators.register()
        panels.register()
        
    @classmethod
    def on_unregister(cls):
        panels.unregister()
        operators.unregister()
'''
    with open(path / "__init__.py", "w") as f:
        f.write(content)

def create_operators_file(path, fid, title):
    op_idname = f"{fid}.demo_operator"
    content = f'''import bpy

class {fid.upper()}_OT_demo(bpy.types.Operator):
    """Demo Operator for {title}"""
    bl_idname = "{op_idname}"
    bl_label = "Demo Operator"
    
    def execute(self, context):
        self.report({{'INFO'}}, "Hello from {title}!")
        return {{'FINISHED'}}

classes = (
    {fid.upper()}_OT_demo,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
'''
    with open(path / "operators.py", "w") as f:
        f.write(content)

def create_panels_file(path, fid, title):
    panel_idname = f"{fid.upper()}_PT_main_panel"
    op_idname = f"{fid}.demo_operator"
    content = f'''import bpy
from CORE.icons import Icons

# NOTE: Avoid importing Feature class here to prevent circular imports
# Use FEATURE.module_registry.ModuleRegistry.get_feature("{fid}") if needed

class {panel_idname}(bpy.types.Panel):
    """{title} Panel"""
    bl_label = "{title}"
    bl_idname = "{panel_idname}"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Framework'
    
    def draw(self, context):
        layout = self.layout
        
        # Use Icons class for all icons
        # Examples:
        # - Icons.FEATURE_DEFAULT (plugin icon)
        # - Icons.UI_SETTINGS (settings icon)
        # - Icons.ACTION_PLAY (play icon)
        # See CORE/icons.py for full list
        
        layout.label(text="Welcome to {title}", icon=Icons.FEATURE_DEFAULT)
        layout.operator("{op_idname}", icon=Icons.ACTION_PLAY)

classes = (
    {panel_idname},
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
'''
    with open(path / "panels.py", "w") as f:
        f.write(content)

