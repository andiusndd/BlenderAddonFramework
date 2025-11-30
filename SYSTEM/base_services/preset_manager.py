import json
import os
from pathlib import Path
from AUDIT.logger import log

class PresetManager:
    """
    Unified Preset System
    - Save/Load JSON presets
    - Standardized location: PRESETS/<feature_id>/
    """
    
    @staticmethod
    def get_preset_dir(feature_id):
        # Use addon-local presets folder for now
        # In production, might use bpy.utils.user_resource('SCRIPTS')
        root = Path(__file__).parent.parent.parent.parent / "PRESETS"
        path = root / feature_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    @staticmethod
    def save_preset(feature_id, preset_name, data):
        """Save data to JSON preset"""
        try:
            directory = PresetManager.get_preset_dir(feature_id)
            filepath = directory / f"{preset_name}.json"
            
            with open(filepath, 'w') as f:
                json.dump(data, f, indent=4)
                
            log(f"Saved preset '{preset_name}' for {feature_id}", 'INFO', 'PRESET')
            return True
        except Exception as e:
            log(f"Failed to save preset: {e}", 'ERROR', 'PRESET')
            return False

    @staticmethod
    def load_preset(feature_id, preset_name):
        """Load data from JSON preset"""
        try:
            directory = PresetManager.get_preset_dir(feature_id)
            filepath = directory / f"{preset_name}.json"
            
            if not filepath.exists():
                log(f"Preset not found: {preset_name}", 'WARNING', 'PRESET')
                return None
                
            with open(filepath, 'r') as f:
                data = json.load(f)
                
            log(f"Loaded preset '{preset_name}' for {feature_id}", 'DEBUG', 'PRESET')
            return data
        except Exception as e:
            log(f"Failed to load preset: {e}", 'ERROR', 'PRESET')
            return None

    @staticmethod
    def list_presets(feature_id):
        """List available presets"""
        directory = PresetManager.get_preset_dir(feature_id)
        if not directory.exists():
            return []
        return [f.stem for f in directory.glob("*.json")]
