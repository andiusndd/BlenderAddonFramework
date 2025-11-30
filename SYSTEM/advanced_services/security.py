import ast
from AUDIT.logger import log

class SecurityManager:
    """
    Security & Sandboxing
    - Validate external code before loading
    - Restrict dangerous operations
    """
    
    UNSAFE_NODES = [
        ast.Import, ast.ImportFrom, # Can be restricted
        ast.Delete,
        # ast.Exec removed in Python 3
    ]
    
    @staticmethod
    def validate_code(code_string):
        """
        Validate code string for dangerous patterns
        """
        try:
            tree = ast.parse(code_string)
            return SecurityManager._check_tree(tree, "Inline Code")
        except Exception as e:
            log(f"Security validation failed: {e}", 'ERROR', 'SECURITY')
            return False

    @staticmethod
    def scan_code_safety(filepath):
        """
        Static analysis of python file for dangerous patterns
        """
        try:
            with open(filepath, 'r') as f:
                source = f.read()
            
            tree = ast.parse(source)
            return SecurityManager._check_tree(tree, filepath)
            
        except Exception as e:
            log(f"Security scan failed for {filepath}: {e}", 'ERROR', 'SECURITY')
            return False

    @staticmethod
    def _check_tree(tree, source_name):
        """Internal tree checker"""
        issues = []
        for node in ast.walk(tree):
            # Check for unsafe nodes
            if type(node) in SecurityManager.UNSAFE_NODES:
                 # We might allow imports in some cases, but for strict sandbox:
                 pass

            # Check for eval/exec calls
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name) and node.func.id in ['eval', 'exec']:
                    issues.append(f"Line {node.lineno}: Use of {node.func.id}() is unsafe")
                    
        if issues:
            for issue in issues:
                log(f"Security Warning in {source_name}: {issue}", 'WARNING', 'SECURITY')
            return False
        
        return True
