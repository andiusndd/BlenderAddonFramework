import bpy
from AUDIT.logger import log
from SYSTEM.base_services.feature_flags import FeatureFlagManager

class FrameworkPreferences(bpy.types.AddonPreferences):
    """
    Central Preferences Panel
    - Manages global settings
    - Integration with Feature Flags
    """
    # Must match __init__.py bl_info['name'] or package name
    # Since we are in a sub-module, we need to know the package name dynamically
    # For now, hardcoding the likely package name
    bl_idname = __package__.split('.')[0] 

    # Global Settings
    enable_debug_mode: bpy.props.BoolProperty(
        name="Enable Debug Mode",
        default=False,
        description="Show debug logs and panel"
    )
    
    auto_save_presets: bpy.props.BoolProperty(
        name="Auto-Save Presets",
        default=True
    )

    def draw(self, context):
        layout = self.layout
        
        # General Settings
        box = layout.box()
        box.label(text="General Settings", icon='PREFERENCES')
        box.prop(self, "enable_debug_mode")
        box.prop(self, "auto_save_presets")
        
        # Feature Flags Integration
        box = layout.box()
        box.label(text="Feature Management", icon='PLUGIN')
        
        flags = FeatureFlagManager.get_instance()
        # In a real implementation, we would iterate over registered features
        # For now, showing a placeholder or manually added flags
        # layout.prop(...) 

def register():
    # AddonPreferences should only be registered once
    # Check if already registered (Blender may auto-register it)
    try:
        # Try to get the class - if it exists, it's already registered
        bpy.types.AddonPreferences.bl_rna_get_subclass_py(FrameworkPreferences.bl_idname)
        log("Preferences already registered (auto-registered by Blender)", 'DEBUG', 'SETTINGS')
    except:
        # Not registered yet, register it
        try:
            bpy.utils.register_class(FrameworkPreferences)
            log("Registered preferences", 'DEBUG', 'SETTINGS')
        except Exception as e:
            log(f"Failed to register preferences: {e}", 'WARNING', 'SETTINGS')

def unregister():
    try:
        bpy.utils.unregister_class(FrameworkPreferences)
    except:
        pass
