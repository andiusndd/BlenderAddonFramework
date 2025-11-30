import bpy
from FEATURE.feature_base import FeatureBase
from SYSTEM.base_services.preset_manager import PresetManager
from . import panels

class Feature(FeatureBase):
    """
    Example Materials Feature
    Demonstrates:
    - Preset management
    - Inter-module communication (dependency on UV Tools)
    """
    
    FEATURE_ID = "example_materials"
    FEATURE_NAME = "Material Manager"
    FEATURE_VERSION = "1.0.0"
    
    # Optional: Declare dependency
    # DEPENDENCIES = ["example_uv_tools"]
    
    @classmethod
    def on_register(cls):
        cls.log("Registering Material Manager...")
        panels.register()
        
    @classmethod
    def on_unregister(cls):
        panels.unregister()
        
    @classmethod
    def save_material_preset(cls, mat_name):
        mat = bpy.data.materials.get(mat_name)
        if mat:
            data = {
                "diffuse_color": list(mat.diffuse_color),
                "roughness": mat.roughness if hasattr(mat, "roughness") else 0.5
            }
            PresetManager.save_preset(cls.FEATURE_ID, mat_name, data)
            cls.log(f"Saved preset for {mat_name}")
            
    @classmethod
    def load_material_preset(cls, preset_name):
        data = PresetManager.load_preset(cls.FEATURE_ID, preset_name)
        if data:
            cls.log(f"Loaded data: {data}")
            # Logic to apply material would go here
