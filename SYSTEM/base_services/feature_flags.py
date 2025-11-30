import bpy
import json
from pathlib import Path
from AUDIT.logger import log

class FeatureFlagManager:
    """
    Runtime Feature Control
    - Enable/Disable features dynamically
    - Persist user preferences
    """
    _instance = None
    _flags = {}
    
    def __init__(self):
        self.config_path = Path(bpy.utils.user_resource('SCRIPTS')) / "presets" / "framework_flags.json"
        self.load_flags()
        
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = FeatureFlagManager()
        return cls._instance
        
    def load_flags(self):
        """Load flags from disk"""
        if self.config_path.exists():
            try:
                with open(self.config_path, 'r') as f:
                    self._flags = json.load(f)
                log(f"Loaded feature flags: {self._flags}", 'DEBUG', 'FLAGS')
            except Exception as e:
                log(f"Failed to load flags: {e}", 'ERROR', 'FLAGS')
                self._flags = {}
        else:
            self._flags = {}

    def save_flags(self):
        """Save flags to disk"""
        try:
            self.config_path.parent.mkdir(parents=True, exist_ok=True)
            with open(self.config_path, 'w') as f:
                json.dump(self._flags, f, indent=4)
            log("Saved feature flags", 'DEBUG', 'FLAGS')
        except Exception as e:
            log(f"Failed to save flags: {e}", 'ERROR', 'FLAGS')

    def is_enabled(self, feature_id):
        """Check if feature is enabled (default True)"""
        return self._flags.get(feature_id, True)
        
    def set_enabled(self, feature_id, enabled):
        """Set feature state"""
        self._flags[feature_id] = enabled
        self.save_flags()
        log(f"Feature '{feature_id}' set to {enabled}", 'INFO', 'FLAGS')

# Helper
def is_feature_enabled(feature_id):
    return FeatureFlagManager.get_instance().is_enabled(feature_id)
