"""
Auto-Discovery System for Features
- Scans modules/ directory
- Imports modules
- Registers valid features with proper dependency ordering
"""

from __future__ import annotations
import importlib
import sys
from collections import deque
from pathlib import Path
from typing import Type, Optional

from AUDIT.logger import log
from .module_registry import ModuleRegistry
from .feature_base import FeatureBase
from AUDIT.feature_auditor import FeatureAuditor


class FeatureDiscovery:
    """
    Auto-Discovery System
    - Scans modules/ directory
    - Imports modules
    - Registers valid features with topological sorting
    """
    
    @staticmethod
    def discover_and_register(modules_path: Path) -> None:
        """
        Scan and register all features in path.
        Features are sorted topologically based on dependencies.
        """
        log(f"Scanning for features in: {modules_path}", 'INFO', 'DISCOVERY')
        
        discovered_features: list[Type[FeatureBase]] = []
        
        # Ensure path is in sys.path
        if str(modules_path) not in sys.path:
            sys.path.append(str(modules_path))
            
        # Scan directories
        for item in modules_path.iterdir():
            if item.is_dir() and (item / "__init__.py").exists():
                module_name = item.name
                try:
                    full_name = f"modules.{module_name}"
                    if full_name in sys.modules:
                        module = importlib.reload(sys.modules[full_name])
                    else:
                        module = importlib.import_module(full_name)
                    
                    feature_class = getattr(module, 'Feature', None)
                    if feature_class and issubclass(feature_class, FeatureBase):
                        discovered_features.append(feature_class)
                    else:
                        log(f"Module '{module_name}' has no valid 'Feature' class", 'WARNING', 'DISCOVERY')
                        
                except Exception as e:
                    log(f"Failed to load module '{module_name}': {e}", 'ERROR', 'DISCOVERY')
                    import traceback
                    traceback.print_exc()

        # Detect cycles first
        cycles = FeatureDiscovery._detect_cycles(discovered_features)
        if cycles:
            for cycle in cycles:
                cycle_str = " -> ".join(cycle)
                log(f"Circular dependency detected: {cycle_str}", 'ERROR', 'DISCOVERY')
            
            # Get all features involved in cycles
            features_in_cycles: set[str] = set()
            for cycle in cycles:
                features_in_cycles.update(cycle)
            
            # Filter out features in cycles
            discovered_features = [
                f for f in discovered_features 
                if f.FEATURE_ID not in features_in_cycles
            ]

        # Sort by dependencies (Topological Sort using Kahn's algorithm)
        sorted_features = FeatureDiscovery._resolve_dependencies(discovered_features)
        
        # Register
        for feature in sorted_features:
            if FeatureAuditor.validate_feature_structure(feature):
                if ModuleRegistry.register_feature(feature):
                    try:
                        feature.on_register()
                    except Exception as e:
                        log(f"Error in on_register for {feature.FEATURE_ID}: {e}", 'ERROR', 'DISCOVERY')

    @staticmethod
    def _resolve_dependencies(features: list[Type[FeatureBase]]) -> list[Type[FeatureBase]]:
        """
        Topological sort using Kahn's algorithm.
        
        Algorithm:
        1. Build adjacency list and in-degree count
        2. Start with nodes having in-degree 0
        3. Process queue, reducing in-degrees
        4. Return sorted list (dependencies before dependents)
        """
        if not features:
            return []
        
        # Build feature map for quick lookup
        feature_map: dict[str, Type[FeatureBase]] = {
            f.FEATURE_ID: f for f in features if f.FEATURE_ID
        }
        
        # Filter out features with missing dependencies
        valid_features: list[Type[FeatureBase]] = []
        for feature in features:
            if not feature.FEATURE_ID:
                continue
            
            missing_deps = [
                dep for dep in (feature.DEPENDENCIES or [])
                if dep not in feature_map
            ]
            
            if missing_deps:
                log(f"Feature '{feature.FEATURE_ID}' has missing dependencies: {missing_deps}", 
                    'WARNING', 'DISCOVERY')
                continue
            
            valid_features.append(feature)
        
        if not valid_features:
            return []
        
        # Rebuild feature map with only valid features
        feature_map = {f.FEATURE_ID: f for f in valid_features}
        
        # Build in-degree count and adjacency list
        in_degree: dict[str, int] = {f.FEATURE_ID: 0 for f in valid_features}
        dependents: dict[str, list[str]] = {f.FEATURE_ID: [] for f in valid_features}
        
        for feature in valid_features:
            for dep in (feature.DEPENDENCIES or []):
                if dep in feature_map:
                    in_degree[feature.FEATURE_ID] += 1
                    dependents[dep].append(feature.FEATURE_ID)
        
        # Start with features that have no dependencies (in-degree 0)
        queue: deque[str] = deque([
            fid for fid, degree in in_degree.items() if degree == 0
        ])
        
        sorted_ids: list[str] = []
        
        while queue:
            current = queue.popleft()
            sorted_ids.append(current)
            
            # Reduce in-degree for all dependents
            for dependent in dependents[current]:
                in_degree[dependent] -= 1
                if in_degree[dependent] == 0:
                    queue.append(dependent)
        
        # Convert back to feature classes
        return [feature_map[fid] for fid in sorted_ids if fid in feature_map]

    @staticmethod
    def _detect_cycles(features: list[Type[FeatureBase]]) -> list[list[str]]:
        """
        Detect circular dependencies using DFS.
        Returns list of cycles found (each cycle is a list of feature IDs).
        """
        if not features:
            return []
        
        # Build feature map
        feature_map: dict[str, Type[FeatureBase]] = {
            f.FEATURE_ID: f for f in features if f.FEATURE_ID
        }
        
        # Build adjacency list (feature -> its dependencies)
        adj: dict[str, list[str]] = {}
        for feature in features:
            if feature.FEATURE_ID:
                deps = [d for d in (feature.DEPENDENCIES or []) if d in feature_map]
                adj[feature.FEATURE_ID] = deps
        
        cycles: list[list[str]] = []
        visited: set[str] = set()
        rec_stack: set[str] = set()
        
        def dfs(node: str, path: list[str]) -> None:
            visited.add(node)
            rec_stack.add(node)
            path.append(node)
            
            for neighbor in adj.get(node, []):
                if neighbor not in visited:
                    dfs(neighbor, path)
                elif neighbor in rec_stack:
                    # Found a cycle
                    cycle_start = path.index(neighbor)
                    cycle = path[cycle_start:] + [neighbor]
                    cycles.append(cycle)
            
            path.pop()
            rec_stack.remove(node)
        
        for feature_id in adj:
            if feature_id not in visited:
                dfs(feature_id, [])
        
        return cycles
