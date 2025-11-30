import bpy
from FEATURE.feature_base import FeatureBase
from . import operators, panels
from AUDIT.logger import log

class Feature(FeatureBase):
    """
    Showcase Feature
    Demonstrates all framework capabilities:
    - Events
    - Async Tasks
    - Logging
    - Presets
    - Hot Reload
    """
    
    FEATURE_ID = "example_showcase"
    FEATURE_NAME = "Framework Showcase"
    FEATURE_VERSION = "1.1.0"
    
    @classmethod
    def on_register(cls):
        log("Registering Showcase Feature...", 'INFO', 'SHOWCASE')
        operators.register()
        panels.register()
        
    @classmethod
    def on_unregister(cls):
        panels.unregister()
        operators.unregister()
        log("Unregistered Showcase Feature", 'INFO', 'SHOWCASE')
        
    @classmethod
    def demo_method(cls):
        """Example method called via Registry"""
        return "Hello from Registry!"
