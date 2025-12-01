"""
Central Registry for Features.
Tracks registered features and facilitates inter-module communication.
Thread-safe implementation using RLock.
"""

from __future__ import annotations
import threading
from typing import Any, ClassVar, Optional, Type, TYPE_CHECKING

from AUDIT.logger import log
from SYSTEM.base_services.api_versioning import APIVersionManager

if TYPE_CHECKING:
    from FEATURE.feature_base import FeatureBase


class ModuleRegistry:
    """
    Central Registry for Features
    - Tracks registered features
    - Facilitates inter-module communication
    - Thread-safe operations
    """
    
    _features: ClassVar[dict[str, Type[FeatureBase]]] = {}  # {feature_id: feature_class}
    _apis: ClassVar[dict[str, dict[str, Any]]] = {}  # {feature_id: api_dict}
    _lock: ClassVar[threading.RLock] = threading.RLock()
    
    @classmethod
    def register_feature(cls, feature_class: Type[FeatureBase]) -> bool:
        """
        Register a feature class.
        
        Args:
            feature_class: The feature class to register
            
        Returns:
            True if registration successful, False otherwise
        """
        with cls._lock:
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
    def unregister_feature(cls, feature_id: str) -> None:
        """
        Unregister a feature.
        
        Args:
            feature_id: The ID of the feature to unregister
        """
        with cls._lock:
            if feature_id in cls._features:
                del cls._features[feature_id]
                if feature_id in cls._apis:
                    del cls._apis[feature_id]
                log(f"Unregistered feature: {feature_id}", 'INFO', 'REGISTRY')
            
    @classmethod
    def get_feature(cls, feature_id: str) -> Optional[Type[FeatureBase]]:
        """
        Get a feature class by ID.
        
        Args:
            feature_id: The ID of the feature
            
        Returns:
            The feature class, or None if not found
        """
        with cls._lock:
            return cls._features.get(feature_id)
        
    @classmethod
    def get_all_features(cls) -> list[Type[FeatureBase]]:
        """
        Get all registered feature classes.
        
        Returns:
            List of all registered feature classes
        """
        with cls._lock:
            return list(cls._features.values())
        
    @classmethod
    def call(cls, feature_id: str, method_name: str, *args: Any, **kwargs: Any) -> Any:
        """
        Safe Inter-Module Call.
        
        Args:
            feature_id: The ID of the feature to call
            method_name: The method name to call
            *args: Positional arguments
            **kwargs: Keyword arguments
            
        Returns:
            The result of the method call, or None if failed
        """
        with cls._lock:
            if feature_id not in cls._apis:
                log(f"Call failed: Feature '{feature_id}' not found", 'ERROR', 'REGISTRY')
                return None
                
            api = cls._apis[feature_id]
            if method_name not in api:
                log(f"Call failed: Method '{method_name}' not found in '{feature_id}'", 'ERROR', 'REGISTRY')
                return None
            
            method = api[method_name]
        
        # Execute outside lock to prevent deadlocks
        try:
            return method(*args, **kwargs)
        except Exception as e:
            log(f"Error calling {feature_id}.{method_name}: {e}", 'ERROR', 'REGISTRY')
            return None
    
    @classmethod
    def clear(cls) -> None:
        """Clear all registered features. Useful for testing."""
        with cls._lock:
            cls._features.clear()
            cls._apis.clear()
