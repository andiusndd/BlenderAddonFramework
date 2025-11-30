import bpy
from CORE.icons import Icons
from FEATURE.module_registry import ModuleRegistry

class MAT_PT_main_panel(bpy.types.Panel):
    """Material Manager Panel"""
    bl_label = "Material Manager"
    bl_idname = "MAT_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Framework'
    
    def draw(self, context):
        layout = self.layout
        layout.label(text="Preset System Demo", icon=Icons.FEATURE_MAT)
        
        # Simple UI to save active material as preset
        obj = context.active_object
        if obj and obj.active_material:
            mat = obj.active_material
            op = layout.operator("framework.save_preset_demo", text=f"Save '{mat.name}' Preset", icon=Icons.ACTION_SAVE)
            op.mat_name = mat.name

class MAT_OT_save_preset(bpy.types.Operator):
    """Demo Operator to save preset"""
    bl_idname = "framework.save_preset_demo"
    bl_label = "Save Preset"
    
    mat_name: bpy.props.StringProperty()
    
    def execute(self, context):
        # Use Registry to call feature method (avoid circular import)
        feature = ModuleRegistry.get_feature("example_materials")
        if feature:
            feature.save_material_preset(self.mat_name)
        return {'FINISHED'}

classes = (
    MAT_PT_main_panel,
    MAT_OT_save_preset,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
