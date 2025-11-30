import bpy
from CORE.icons import Icons

# NOTE: Avoid importing Feature class here to prevent circular imports
# Use FEATURE.module_registry.ModuleRegistry.get_feature("example_showcase") if needed

class SHOWCASE_PT_main_panel(bpy.types.Panel):
    """Showcase Panel"""
    bl_label = "Framework Showcase"
    bl_idname = "SHOWCASE_PT_main_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Framework'
    
    def draw(self, context):
        layout = self.layout
        
        # --- BASE SERVICES ---
        box = layout.box()
        box.label(text="Base Services", icon=Icons.UI_PREFERENCES)
        
        row = box.row()
        row.operator("showcase.demo_registry", icon=Icons.GRAPH_NODETREE)
        row.operator("showcase.demo_flags", icon=Icons.STATE_CHECKBOX)
        
        row = box.row()
        row.operator("showcase.demo_transaction", icon=Icons.TIME_RECOVER)
        row.operator("showcase.demo_api_version", icon=Icons.HELP_QUESTION)
        
        row = box.row()
        row.operator("showcase.demo_preset", icon=Icons.TOOL_PRESET)
        row.operator("showcase.demo_migration", icon=Icons.FILE_REFRESH)
        
        # --- CORE SERVICES ---
        box = layout.box()
        box.label(text="Core Services", icon=Icons.UI_SETTINGS)
        
        row = box.row()
        row.operator("showcase.demo_logging", icon=Icons.FILE_TEXT)
        row.operator("showcase.demo_i18n", icon=Icons.WORLD)
        
        # --- ADVANCED SERVICES ---
        box = layout.box()
        box.label(text="Advanced Services", icon=Icons.UI_MODIFIER)
        
        row = box.row()
        row.operator("showcase.demo_event", icon=Icons.STATE_RADIO_ON)
        row.operator("showcase.demo_async", icon=Icons.TIME_CLOCK)
        
        row = box.row()
        row.operator("showcase.demo_profiler", icon=Icons.TIME_SORTTIME)
        row.operator("showcase.demo_resource", icon=Icons.RES_MEMORY)
        
        row = box.row()
        row.operator("showcase.demo_security", icon=Icons.STATE_LOCKED)
        row.operator("showcase.demo_cloud", icon=Icons.NET_INTERNET)
        
        row = box.row()
        row.operator("showcase.demo_settings", icon=Icons.TOOL_SETTINGS)
        
        # --- v2.0 FOUNDATION ---
        box = layout.box()
        box.label(text="v2.0 Foundation", icon=Icons.UI_EXPERIMENTAL)
        
        row = box.row()
        row.operator("showcase.demo_ai", icon=Icons.LIGHT)
        
        # Info
        layout.separator()
        layout.label(text="See Debug Panel for logs", icon=Icons.STATUS_INFO)

classes = (
    SHOWCASE_PT_main_panel,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

