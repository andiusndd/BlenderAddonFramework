import bpy
import os
import sys
from pathlib import Path

# Import Audit Layer
from AUDIT.logger import log
from AUDIT import debug_panel

# Import System Services
from SYSTEM.base_services import feature_flags
from SYSTEM.base_services import preset_manager
from SYSTEM.base_services import api_versioning
from SYSTEM.base_services import migration_manager
from SYSTEM.base_services import transaction_manager

# Import Feature Framework
from FEATURE import auto_discovery

class AddonManager:
    """
    Central Manager for Addon Lifecycle
    - Orchestrates layer loading (Audit -> System -> Features)
    - Handles safe registration
    - Provides global access to addon state
    """
    
    _instance = None
    
    def __init__(self):
        self.root_path = Path(__file__).parent.parent
        self.is_ready = False
        
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = AddonManager()
        return cls._instance
    
    def startup(self):
        """Initialize all layers"""
        print("[AddonManager] Starting up...")
        
        # 1. Initialize Audit Layer
        log("Initializing Audit Layer...", 'INFO', 'CORE')
        debug_panel.register()
        
        # 2. Initialize System Services
        log("Initializing System Services...", 'INFO', 'CORE')
        feature_flags.FeatureFlagManager.get_instance()
        
        # Initialize Advanced Services
        from SYSTEM.advanced_services import settings, async_tasks, hot_reload
        from SYSTEM.advanced_services import dependency_graph, web_dashboard
        settings.register()
        async_tasks.register()
        hot_reload.register()
        dependency_graph.register()
        web_dashboard.register()
        
        # Initialize other services (lazy load or static)
        from SYSTEM.advanced_services import i18n_manager
        i18n_manager.I18nManager.load_language("en_US") # Default
        
        # 3. Discover and Register Features
        log("Discovering Features...", 'INFO', 'CORE')
        modules_path = self.root_path / "modules"
        auto_discovery.FeatureDiscovery.discover_and_register(modules_path)
        
        self.is_ready = True
        log("Startup complete.", 'INFO', 'CORE')

    def shutdown(self):
        """Cleanup all layers"""
        print("[AddonManager] Shutting down...")
        
        # Cleanup Audit Layer
        debug_panel.unregister()
        
        self.is_ready = False

# Global instance
manager = AddonManager()

def register():
    manager.startup()

def unregister():
    manager.shutdown()
