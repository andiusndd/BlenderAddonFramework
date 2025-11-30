import bpy
from .icons import Icons

class FRAMEWORK_PT_core_panel(bpy.types.Panel):
    """
    Minimal Core Panel
    - Always visible
    - Shows status and version
    - Entry point for debug/settings
    """
    bl_label = "Framework Core"
    bl_idname = "FRAMEWORK_PT_core_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Framework'
    bl_order = 0  # Always top
    
    def draw(self, context):
        layout = self.layout
        
        # Status Header
        box = layout.box()
        row = box.row()
        row.label(text="Status: Active", icon=Icons.STATUS_ACTIVE)
        row.label(text="v1.0.0")
        
        # Placeholder for future info
        col = layout.column()
        col.label(text="Core Layer: OK", icon=Icons.ACTION_SAVE)

classes = (
    FRAMEWORK_PT_core_panel,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
