from AUDIT.logger import log

class APIVersionManager:
    """
    API Versioning System
    - Manage API versions for inter-module communication
    - Handle deprecation warnings
    """
    
    _versions = {} # {feature_id: version_str}
    
    @classmethod
    def register_version(cls, feature_id, version):
        cls._versions[feature_id] = version
        log(f"Registered API version for {feature_id}: {version}", 'DEBUG', 'API')
        
    @classmethod
    def check_compatibility(cls, feature_id, required_version):
        """
        Check if feature meets required version
        Simple semantic versioning check (Major.Minor.Patch)
        """
        current = cls._versions.get(feature_id)
        if not current:
            return False
            
        # TODO: Implement full semver check
        # For now, exact match or simple string compare
        return current >= required_version
        
    @staticmethod
    def deprecated(since_version, replacement=None):
        """Decorator for deprecated methods"""
        def decorator(func):
            def wrapper(*args, **kwargs):
                msg = f"Method '{func.__name__}' is deprecated since v{since_version}."
                if replacement:
                    msg += f" Use '{replacement}' instead."
                log(msg, 'WARNING', 'API')
                return func(*args, **kwargs)
            return wrapper
        return decorator
