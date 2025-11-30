from AUDIT.logger import log
from FEATURE.module_registry import ModuleRegistry

class FeatureBase:
    """
    Abstract Base Class for all Features
    - Defines lifecycle hooks
    - Provides access to framework services
    """
    
    # Metadata (Required)
    FEATURE_ID = None
    FEATURE_NAME = None
    FEATURE_VERSION = "1.0.0"
    
    # Dependencies (Optional)
    DEPENDENCIES = [] # List of feature_ids
    
    @classmethod
    def on_validate(cls):
        """Called before registration. Return False to skip."""
        return True
        
    @classmethod
    def on_register(cls):
        """Called when feature is registered"""
        pass
        
    @classmethod
    def on_unregister(cls):
        """Called when feature is unregistered"""
        pass
        
    @classmethod
    def on_enable(cls):
        """Called when feature is enabled via flags"""
        pass
        
    @classmethod
    def on_disable(cls):
        """Called when feature is disabled via flags"""
        pass
        
    @classmethod
    def get_api(cls):
        """Return dict of public methods for other features"""
        return {}
        
    # Helper methods
    @staticmethod
    def log(message, level='INFO'):
        """Log with feature context"""
        # Need to get class name dynamically if possible, or use generic
        log(message, level, 'FEATURE')
        
    @staticmethod
    def call_feature(feature_id, method, *args, **kwargs):
        """Call another feature's API safely"""
        return ModuleRegistry.call(feature_id, method, *args, **kwargs)
