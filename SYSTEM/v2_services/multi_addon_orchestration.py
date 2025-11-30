"""
Multi-Addon Orchestration (v2.0)
- Coordinate multiple addons
- Shared services
- Cross-addon communication
"""

import bpy
from AUDIT.logger import log

class AddonOrchestrator:
    """
    Multi-Addon Orchestration System
    - Detect other framework-based addons
    - Enable cross-addon communication
    - Shared resource management
    """
    
    _registered_addons = {}
    _shared_services = {}
    
    @classmethod
    def register_addon(cls, addon_id, addon_info):
        """
        Register an addon with the orchestrator
        
        Args:
            addon_id: Unique addon identifier
            addon_info: Dict with addon metadata
        """
        cls._registered_addons[addon_id] = addon_info
        log(f"Registered addon: {addon_id}", 'INFO', 'ORCHESTRATOR')
    
    @classmethod
    def unregister_addon(cls, addon_id):
        """Unregister an addon"""
        if addon_id in cls._registered_addons:
            del cls._registered_addons[addon_id]
            log(f"Unregistered addon: {addon_id}", 'INFO', 'ORCHESTRATOR')
    
    @classmethod
    def get_addon(cls, addon_id):
        """Get addon info"""
        return cls._registered_addons.get(addon_id)
    
    @classmethod
    def list_addons(cls):
        """List all registered addons"""
        return list(cls._registered_addons.keys())
    
    @classmethod
    def call_addon_api(cls, addon_id, method, *args, **kwargs):
        """
        Call API method from another addon
        
        Example:
            AddonOrchestrator.call_addon_api("other_addon", "get_data")
        """
        addon = cls.get_addon(addon_id)
        if not addon:
            log(f"Addon not found: {addon_id}", 'ERROR', 'ORCHESTRATOR')
            return None
        
        if 'api' in addon and method in addon['api']:
            return addon['api'][method](*args, **kwargs)
        
        log(f"Method not found: {method} in {addon_id}", 'ERROR', 'ORCHESTRATOR')
        return None
    
    @classmethod
    def register_shared_service(cls, service_name, service_instance):
        """
        Register a shared service accessible by all addons
        
        Example:
            AddonOrchestrator.register_shared_service("cache", CacheService())
        """
        cls._shared_services[service_name] = service_instance
        log(f"Registered shared service: {service_name}", 'INFO', 'ORCHESTRATOR')
    
    @classmethod
    def get_shared_service(cls, service_name):
        """Get a shared service"""
        return cls._shared_services.get(service_name)


# Example: Auto-register this addon
def register():
    AddonOrchestrator.register_addon("blender_addon_framework", {
        'name': 'Blender Addon Framework',
        'version': '2.0.0',
        'api': {
            # Expose framework APIs
            'get_logger': lambda: log,
            'get_registry': lambda: None,  # Add actual registry
        }
    })


def unregister():
    AddonOrchestrator.unregister_addon("blender_addon_framework")
