import bpy
from FEATURE.feature_base import FeatureBase
from . import operators, panels

class Feature(FeatureBase):
    """
    Example UV Tools Feature
    Demonstrates:
    - Basic feature structure
    - Operator registration
    - Panel registration
    """
    
    FEATURE_ID = "example_uv_tools"
    FEATURE_NAME = "UV Tools"
    FEATURE_VERSION = "1.0.0"
    
    @classmethod
    def on_register(cls):
        cls.log("Registering UV Tools...")
        operators.register()
        panels.register()
        
    @classmethod
    def on_unregister(cls):
        cls.log("Unregistering UV Tools...")
        panels.unregister()
        operators.unregister()
        
    @classmethod
    def get_api(cls):
        return {
            "smart_unwrap": operators.smart_unwrap_logic
        }
