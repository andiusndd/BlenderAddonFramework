from AUDIT.logger import log
from SYSTEM.base_services.api_versioning import APIVersionManager

class ModuleRegistry:
    """
    Central Registry for Features
    - Tracks registered features
    - Facilitates inter-module communication
    """
    
    _features = {} # {feature_id: feature_class}
    _apis = {}     # {feature_id: api_dict}
    
    @classmethod
    def register_feature(cls, feature_class):
        """Register a feature class"""
        fid = feature_class.FEATURE_ID
        if not fid:
            log(f"Cannot register feature without ID: {feature_class}", 'ERROR', 'REGISTRY')
            return False
            
        if fid in cls._features:
            log(f"Feature already registered: {fid}", 'WARNING', 'REGISTRY')
            return False
            
        cls._features[fid] = feature_class
        cls._apis[fid] = feature_class.get_api()
        
        # Register version
        APIVersionManager.register_version(fid, feature_class.FEATURE_VERSION)
        
        log(f"Registered feature: {fid} v{feature_class.FEATURE_VERSION}", 'INFO', 'REGISTRY')
        return True
        
    @classmethod
    def unregister_feature(cls, feature_id):
        """Unregister a feature"""
        if feature_id in cls._features:
            del cls._features[feature_id]
            if feature_id in cls._apis:
                del cls._apis[feature_id]
            log(f"Unregistered feature: {feature_id}", 'INFO', 'REGISTRY')
            
    @classmethod
    def get_feature(cls, feature_id):
        return cls._features.get(feature_id)
        
    @classmethod
    def get_all_features(cls):
        return list(cls._features.values())
        
    @classmethod
    def call(cls, feature_id, method_name, *args, **kwargs):
        """
        Safe Inter-Module Call
        """
        if feature_id not in cls._apis:
            log(f"Call failed: Feature '{feature_id}' not found", 'ERROR', 'REGISTRY')
            return None
            
        api = cls._apis[feature_id]
        if method_name not in api:
            log(f"Call failed: Method '{method_name}' not found in '{feature_id}'", 'ERROR', 'REGISTRY')
            return None
            
        try:
            return api[method_name](*args, **kwargs)
        except Exception as e:
            log(f"Error calling {feature_id}.{method_name}: {e}", 'ERROR', 'REGISTRY')
            return None
