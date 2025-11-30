import bpy
from FEATURE.feature_base import FeatureBase

# Logic function (separated from operator for API access)
def smart_unwrap_logic(obj, angle_limit=66):
    if obj.type == 'MESH':
        bpy.context.view_layer.objects.active = obj
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=angle_limit)
        bpy.ops.object.mode_set(mode='OBJECT')
        return True
    return False

class UV_OT_smart_unwrap(bpy.types.Operator):
    """Smart Unwrap Selected Objects"""
    bl_idname = "uv_tools.smart_unwrap"
    bl_label = "Smart Unwrap"
    bl_options = {'REGISTER', 'UNDO'}
    
    angle_limit: bpy.props.FloatProperty(
        name="Angle Limit",
        default=66.0,
        min=1.0,
        max=89.0
    )
    
    def execute(self, context):
        count = 0
        for obj in context.selected_objects:
            if smart_unwrap_logic(obj, self.angle_limit):
                count += 1
        
        self.report({'INFO'}, f"Unwrapped {count} objects")
        return {'FINISHED'}

classes = (
    UV_OT_smart_unwrap,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
