"""
Abstract Base Class for all Features.
Defines lifecycle hooks and provides access to framework services.
"""

from __future__ import annotations
from typing import Any, ClassVar, Optional, TYPE_CHECKING

from AUDIT.logger import log

if TYPE_CHECKING:
    from FEATURE.module_registry import ModuleRegistry


class FeatureBase:
    """
    Abstract Base Class for all Features
    - Defines lifecycle hooks
    - Provides access to framework services
    """
    
    # Metadata (Required)
    FEATURE_ID: ClassVar[Optional[str]] = None
    FEATURE_NAME: ClassVar[Optional[str]] = None
    FEATURE_VERSION: ClassVar[str] = "1.0.0"
    
    # Dependencies (Optional) - List of feature_ids this feature depends on
    DEPENDENCIES: ClassVar[list[str]] = []
    
    @classmethod
    def on_validate(cls) -> bool:
        """
        Called before registration. Return False to skip this feature.
        Override to add custom validation logic.
        """
        return True
        
    @classmethod
    def on_register(cls) -> None:
        """
        Called when feature is registered.
        Override to register Blender classes, initialize resources, etc.
        """
        pass
        
    @classmethod
    def on_unregister(cls) -> None:
        """
        Called when feature is unregistered.
        Override to cleanup resources, unregister Blender classes, etc.
        """
        pass
        
    @classmethod
    def on_enable(cls) -> None:
        """
        Called when feature is enabled via feature flags.
        Override to handle enable logic.
        """
        pass
        
    @classmethod
    def on_disable(cls) -> None:
        """
        Called when feature is disabled via feature flags.
        Override to handle disable logic.
        """
        pass
        
    @classmethod
    def get_api(cls) -> dict[str, Any]:
        """
        Return dict of public methods for other features to call.
        Override to expose your feature's API.
        
        Example:
            @classmethod
            def get_api(cls):
                return {
                    "get_data": cls.get_data,
                    "process": cls.process
                }
        """
        return {}
        
    # Helper methods
    @staticmethod
    def log(message: str, level: str = 'INFO') -> None:
        """
        Log a message with feature context.
        
        Args:
            message: The message to log
            level: Log level ('DEBUG', 'INFO', 'WARNING', 'ERROR')
        """
        log(message, level, 'FEATURE')
        
    @staticmethod
    def call_feature(feature_id: str, method: str, *args: Any, **kwargs: Any) -> Any:
        """
        Call another feature's API method safely.
        
        Args:
            feature_id: The ID of the feature to call
            method: The method name to call
            *args: Positional arguments to pass
            **kwargs: Keyword arguments to pass
            
        Returns:
            The result of the method call, or None if failed
        """
        # Import here to avoid circular import
        from FEATURE.module_registry import ModuleRegistry
        return ModuleRegistry.call(feature_id, method, *args, **kwargs)
