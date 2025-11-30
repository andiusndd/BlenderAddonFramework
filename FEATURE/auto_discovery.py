import importlib
import pkgutil
import sys
from pathlib import Path
from AUDIT.logger import log
from .module_registry import ModuleRegistry
from .feature_base import FeatureBase
from AUDIT.feature_auditor import FeatureAuditor

class FeatureDiscovery:
    """
    Auto-Discovery System
    - Scans modules/ directory
    - Imports modules
    - Registers valid features
    """
    
    @staticmethod
    def discover_and_register(modules_path):
        """
        Scan and register all features in path
        """
        log(f"Scanning for features in: {modules_path}", 'INFO', 'DISCOVERY')
        
        discovered_features = []
        
        # Ensure path is in sys.path
        if str(modules_path) not in sys.path:
            sys.path.append(str(modules_path))
            
        # Scan directories
        for item in modules_path.iterdir():
            if item.is_dir() and (item / "__init__.py").exists():
                # It's a package
                module_name = item.name
                try:
                    # Import module
                    # Note: In Blender, we might need relative imports or full package path
                    # For now assuming 'modules' is a package or in path
                    full_name = f"modules.{module_name}"
                    if full_name in sys.modules:
                        module = importlib.reload(sys.modules[full_name])
                    else:
                        module = importlib.import_module(full_name)
                    
                    # Find Feature class
                    feature_class = getattr(module, 'Feature', None)
                    if feature_class and issubclass(feature_class, FeatureBase):
                        discovered_features.append(feature_class)
                    else:
                        log(f"Module '{module_name}' has no valid 'Feature' class", 'WARNING', 'DISCOVERY')
                        
                except Exception as e:
                    log(f"Failed to load module '{module_name}': {e}", 'ERROR', 'DISCOVERY')
                    import traceback
                    traceback.print_exc()

        # Sort by dependencies (Topological Sort)
        sorted_features = FeatureDiscovery._resolve_dependencies(discovered_features)
        
        # Register
        for feature in sorted_features:
            # Validate structure
            if FeatureAuditor.validate_feature_structure(feature):
                # Register
                if ModuleRegistry.register_feature(feature):
                    # Lifecycle hook
                    try:
                        feature.on_register()
                    except Exception as e:
                        log(f"Error in on_register for {feature.FEATURE_ID}: {e}", 'ERROR', 'DISCOVERY')

    @staticmethod
    def _resolve_dependencies(features):
        """
        Simple topological sort
        """
        # TODO: Implement full Kahn's algorithm
        # For now, just return list (assuming no complex deps)
        return features
