from .logger import log

class HealthChecker:
    """
    Logic Validator
    - Checks dependency integrity
    - Detects circular dependencies
    - Validates feature requirements
    """
    
    @staticmethod
    def check_dependencies(features_map):
        """
        Check if all required dependencies exist
        features_map: dict {feature_id: feature_instance}
        """
        issues = []
        
        for feature_id, feature in features_map.items():
            dependencies = getattr(feature, 'DEPENDENCIES', [])
            for dep in dependencies:
                if dep not in features_map:
                    issues.append(f"Feature '{feature_id}' missing dependency: '{dep}'")
                    log(f"Missing dependency: {feature_id} -> {dep}", 'ERROR', 'HEALTH')
        
        return len(issues) == 0, issues

    @staticmethod
    def check_circular_dependencies(features_map):
        """
        Detect circular dependencies using DFS
        """
        visited = set()
        recursion_stack = set()
        cycles = []

        def detect_cycle(feature_id, path):
            visited.add(feature_id)
            recursion_stack.add(feature_id)
            path.append(feature_id)

            feature = features_map.get(feature_id)
            if feature:
                dependencies = getattr(feature, 'DEPENDENCIES', [])
                for dep in dependencies:
                    if dep not in features_map: continue # Skip missing deps (handled by check_dependencies)
                    
                    if dep not in visited:
                        if detect_cycle(dep, path):
                            return True
                    elif dep in recursion_stack:
                        cycle = path[path.index(dep):] + [dep]
                        cycles.append(" -> ".join(cycle))
                        return True

            recursion_stack.remove(feature_id)
            path.pop()
            return False

        for feature_id in features_map:
            if feature_id not in visited:
                detect_cycle(feature_id, [])

        if cycles:
            for cycle in cycles:
                log(f"Circular dependency detected: {cycle}", 'ERROR', 'HEALTH')
            return False, cycles
            
        return True, []
