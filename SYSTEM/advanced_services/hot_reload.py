"""
Hot-Reload System
- Reload features without restarting Blender
- Watch for file changes
- Incremental updates
"""

import bpy
import importlib
import sys
from pathlib import Path
from AUDIT.logger import log
from FEATURE.module_registry import ModuleRegistry

class HotReloadManager:
    """
    Hot-Reload System for Features
    - Reload individual features without restarting Blender
    - Watch for file changes (optional)
    - Preserve state where possible
    """
    
    _watching = False
    _watch_timer = None
    _module_timestamps = {}
    
    @classmethod
    def reload_feature(cls, feature_id):
        """
        Reload a specific feature
        
        Steps:
        1. Unregister feature
        2. Reload Python modules
        3. Re-register feature
        """
        log(f"Hot-reloading feature: {feature_id}", 'INFO', 'HOT_RELOAD')
        
        try:
            # 1. Get feature
            feature = ModuleRegistry.get_feature(feature_id)
            if not feature:
                log(f"Feature not found: {feature_id}", 'ERROR', 'HOT_RELOAD')
                return False
            
            # 2. Unregister
            log(f"Unregistering {feature_id}...", 'DEBUG', 'HOT_RELOAD')
            feature.on_unregister()
            
            # 3. Reload Python modules
            module_name = f"modules.{feature_id}"
            cls._reload_module_recursive(module_name)
            
            # 4. Re-import and re-register
            log(f"Re-registering {feature_id}...", 'DEBUG', 'HOT_RELOAD')
            
            # Import the module again
            module = sys.modules.get(module_name)
            if module:
                importlib.reload(module)
                
                # Get new Feature class
                if hasattr(module, 'Feature'):
                    new_feature = module.Feature
                    
                    # Validate
                    if new_feature.on_validate():
                        # Register
                        new_feature.on_register()
                        
                        # Update registry
                        ModuleRegistry._features[feature_id] = new_feature
                        
                        log(f"Successfully reloaded {feature_id}", 'INFO', 'HOT_RELOAD')
                        return True
            
            log(f"Failed to reload {feature_id}", 'ERROR', 'HOT_RELOAD')
            return False
            
        except Exception as e:
            log(f"Hot-reload error for {feature_id}: {e}", 'ERROR', 'HOT_RELOAD')
            import traceback
            traceback.print_exc()
            return False
    
    @classmethod
    def _reload_module_recursive(cls, module_name):
        """Reload a module and all its submodules"""
        if module_name in sys.modules:
            module = sys.modules[module_name]
            
            # Reload submodules first
            if hasattr(module, '__path__'):
                for submodule_name in list(sys.modules.keys()):
                    if submodule_name.startswith(module_name + '.'):
                        cls._reload_module_recursive(submodule_name)
            
            # Reload this module
            importlib.reload(module)
            log(f"Reloaded module: {module_name}", 'DEBUG', 'HOT_RELOAD')
    
    @classmethod
    def reload_all_features(cls):
        """Reload all features"""
        log("Hot-reloading all features...", 'INFO', 'HOT_RELOAD')
        
        feature_ids = list(ModuleRegistry.get_all_features())
        success_count = 0
        
        for feature_id in feature_ids:
            if cls.reload_feature(feature_id):
                success_count += 1
        
        log(f"Reloaded {success_count}/{len(feature_ids)} features", 'INFO', 'HOT_RELOAD')
        return success_count == len(feature_ids)
    
    @classmethod
    def start_watching(cls, interval=2.0):
        """
        Start watching for file changes
        
        Args:
            interval: Check interval in seconds
        """
        if cls._watching:
            log("Already watching for changes", 'WARNING', 'HOT_RELOAD')
            return
        
        cls._watching = True
        cls._update_timestamps()
        
        # Register timer
        bpy.app.timers.register(cls._check_changes, first_interval=interval, persistent=True)
        
        log(f"Started watching for changes (interval: {interval}s)", 'INFO', 'HOT_RELOAD')
    
    @classmethod
    def stop_watching(cls):
        """Stop watching for file changes"""
        if not cls._watching:
            return
        
        cls._watching = False
        
        if bpy.app.timers.is_registered(cls._check_changes):
            bpy.app.timers.unregister(cls._check_changes)
        
        log("Stopped watching for changes", 'INFO', 'HOT_RELOAD')
    
    @classmethod
    def _update_timestamps(cls):
        """Update file modification timestamps"""
        from pathlib import Path
        
        modules_path = Path(__file__).parent.parent.parent / "modules"
        
        for feature_dir in modules_path.iterdir():
            if not feature_dir.is_dir() or feature_dir.name.startswith('__'):
                continue
            
            for py_file in feature_dir.rglob('*.py'):
                cls._module_timestamps[str(py_file)] = py_file.stat().st_mtime
    
    @classmethod
    def _check_changes(cls):
        """Check for file changes and reload if needed"""
        if not cls._watching:
            return None  # Stop timer
        
        from pathlib import Path
        
        modules_path = Path(__file__).parent.parent.parent / "modules"
        changed_features = set()
        
        for feature_dir in modules_path.iterdir():
            if not feature_dir.is_dir() or feature_dir.name.startswith('__'):
                continue
            
            for py_file in feature_dir.rglob('*.py'):
                filepath = str(py_file)
                current_mtime = py_file.stat().st_mtime
                
                if filepath in cls._module_timestamps:
                    if current_mtime > cls._module_timestamps[filepath]:
                        # File changed!
                        log(f"Detected change: {py_file.name}", 'INFO', 'HOT_RELOAD')
                        changed_features.add(feature_dir.name)
                        cls._module_timestamps[filepath] = current_mtime
                else:
                    # New file
                    cls._module_timestamps[filepath] = current_mtime
        
        # Reload changed features
        for feature_id in changed_features:
            cls.reload_feature(feature_id)
        
        return 2.0  # Continue timer with 2s interval


# Blender Operators for UI

class FRAMEWORK_OT_hot_reload_feature(bpy.types.Operator):
    """Hot-reload a specific feature"""
    bl_idname = "framework.hot_reload_feature"
    bl_label = "Hot Reload Feature"
    
    feature_id: bpy.props.StringProperty()
    
    def execute(self, context):
        if HotReloadManager.reload_feature(self.feature_id):
            self.report({'INFO'}, f"Reloaded {self.feature_id}")
        else:
            self.report({'ERROR'}, f"Failed to reload {self.feature_id}")
        return {'FINISHED'}


class FRAMEWORK_OT_hot_reload_all(bpy.types.Operator):
    """Hot-reload all features"""
    bl_idname = "framework.hot_reload_all"
    bl_label = "Hot Reload All Features"
    
    def execute(self, context):
        if HotReloadManager.reload_all_features():
            self.report({'INFO'}, "Reloaded all features")
        else:
            self.report({'WARNING'}, "Some features failed to reload")
        return {'FINISHED'}


class FRAMEWORK_OT_toggle_watch(bpy.types.Operator):
    """Toggle file watching"""
    bl_idname = "framework.toggle_watch"
    bl_label = "Toggle File Watch"
    
    def execute(self, context):
        if HotReloadManager._watching:
            HotReloadManager.stop_watching()
            self.report({'INFO'}, "Stopped watching")
        else:
            HotReloadManager.start_watching()
            self.report({'INFO'}, "Started watching for changes")
        return {'FINISHED'}


classes = (
    FRAMEWORK_OT_hot_reload_feature,
    FRAMEWORK_OT_hot_reload_all,
    FRAMEWORK_OT_toggle_watch,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    HotReloadManager.stop_watching()
    
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
