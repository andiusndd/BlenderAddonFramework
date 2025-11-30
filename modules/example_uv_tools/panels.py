import bpy
from CORE.icons import Icons

class UV_PT_main_panel(bpy.types.Panel):
    """UV Tools Panel"""
    bl_label = "UV Tools"
    bl_idname = "UV_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Framework'
    
    def draw(self, context):
        layout = self.layout
        layout.operator("uv_tools.smart_unwrap", icon=Icons.FEATURE_UV)

classes = (
    UV_PT_main_panel,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
