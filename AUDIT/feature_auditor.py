from .logger import log
from .health_check import HealthChecker
from .blender_validator import BlenderValidator
from .performance_profiler import PerformanceProfiler, profile

class FeatureAuditor:
    """
    Health Inspector
    - Validates feature structure (static analysis)
    - Runs health checks (dynamic analysis)
    """
    
    @staticmethod
    def validate_feature_structure(feature_class):
        """
        Validate that a feature class follows the FeatureBase interface
        """
        required_attrs = ['FEATURE_ID', 'FEATURE_NAME']
        missing = [attr for attr in required_attrs if not hasattr(feature_class, attr)]
        
        if missing:
            log(f"Feature {feature_class.__name__} missing attributes: {missing}", 'ERROR', 'AUDIT')
            return False
            
        if not feature_class.FEATURE_ID:
            log(f"Feature {feature_class.__name__} has empty FEATURE_ID", 'ERROR', 'AUDIT')
            return False
            
        return True

    @staticmethod
    @profile
    def audit_loaded_features(features_map):
        """
        Run comprehensive audit on all loaded features
        """
        log(f"Auditing {len(features_map)} loaded features...", 'INFO', 'AUDIT')
        
        issues = []
        
        # 1. Dependency Check
        with PerformanceProfiler.measure("audit.dependency_check"):
            deps_ok, dep_issues = HealthChecker.check_dependencies(features_map)
            issues.extend(dep_issues)
        
        # 2. Circular Dependency Check
        with PerformanceProfiler.measure("audit.circular_dependency_check"):
            cycles_ok, cycle_issues = HealthChecker.check_circular_dependencies(features_map)
            issues.extend(cycle_issues)
        
        # 3. Code Quality Check
        with PerformanceProfiler.measure("audit.code_quality_check"):
            quality_ok, quality_issues = FeatureAuditor.audit_code_quality(features_map)
            issues.extend(quality_issues)
        
        # 4. Blender API Validation
        with PerformanceProfiler.measure("audit.blender_validation"):
            blender_ok, blender_issues = BlenderValidator.validate_all_modules()
            issues.extend(blender_issues)
        
        is_healthy = deps_ok and cycles_ok and quality_ok and blender_ok
        
        if is_healthy:
            log("Audit passed: System is healthy", 'INFO', 'AUDIT')
        else:
            log(f"Audit failed: {len(issues)} issues found", 'WARNING', 'AUDIT')
            
        return is_healthy, issues
    
    @staticmethod
    def get_performance_report():
        """Get performance profiling report."""
        return PerformanceProfiler.get_report_dict()
    
    @staticmethod
    def print_performance_report():
        """Print performance profiling report."""
        PerformanceProfiler.print_report()

    @staticmethod
    def audit_code_quality(features_map):
        """
        Check for code quality issues:
        - bl_idname conventions
        - Large files
        - TODOs
        - Print statements
        """
        issues = []
        import inspect
        import os
        
        for feature_id, feature_class in features_map.items():
            # Check 1: bl_idname convention (lowercase, dots)
            # This is hard to check on the class itself without instantiating operators
            # So we'll skip for now or check if we can inspect the module
            
            try:
                module = inspect.getmodule(feature_class)
                if not module or not hasattr(module, '__file__'):
                    continue
                    
                feature_dir = os.path.dirname(module.__file__)
                
                for root, _, files in os.walk(feature_dir):
                    for file in files:
                        if not file.endswith('.py'):
                            continue
                            
                        filepath = os.path.join(root, file)
                        
                        try:
                            # Check 2: File Size
                            size_kb = os.path.getsize(filepath) / 1024
                            if size_kb > 100: # 100KB limit
                                issues.append(f"[{feature_id}] Large file: {file} ({size_kb:.1f}KB)")
                                
                            # Check content - try different encodings
                            content = None
                            for encoding in ['utf-8', 'utf-8-sig', 'latin-1', 'cp1252']:
                                try:
                                    with open(filepath, 'r', encoding=encoding) as f:
                                        content = f.read()
                                    break
                                except UnicodeDecodeError:
                                    continue
                            
                            if content is None:
                                log(f"Could not read {filepath} with any encoding", 'WARNING', 'AUDIT')
                                continue
                                
                            lines = content.splitlines()
                            
                            for i, line in enumerate(lines):
                                # Check 3: TODOs
                                if "# TODO" in line:
                                    issues.append(f"[{feature_id}] TODO found in {file}:{i+1}")
                                    
                                # Check 4: Print statements (should use log)
                                if "print(" in line and not line.strip().startswith("#"):
                                    issues.append(f"[{feature_id}] print() used in {file}:{i+1} (use log instead)")
                                
                                # Check 5: Hardcoded icon strings (should use Icons class)
                                if "icon=" in line and not line.strip().startswith("#"):
                                    # Check if it's using hardcoded string like icon='UV' or icon="UV"
                                    if ("icon='" in line or 'icon="' in line) and "Icons." not in line:
                                        issues.append(f"[{feature_id}] Hardcoded icon in {file}:{i+1} (use Icons class from CORE.icons)")
                        
                        
                        except FileNotFoundError:
                            log(f"File not found during audit: {filepath}", 'WARNING', 'AUDIT')
                        except PermissionError:
                            log(f"Permission denied reading: {filepath}", 'WARNING', 'AUDIT')
                        except Exception as e:
                            log(f"Error reading file {filepath}: {e}", 'WARNING', 'AUDIT')
                            
            except Exception as e:
                log(f"Error auditing {feature_id}: {e}", 'ERROR', 'AUDIT')
                
        return len(issues) == 0, issues

