"""
Blender API Validator
Kiểm tra code tuân thủ Blender conventions để AI không tạo ra code lỗi.
Bao gồm auto-fix suggestions.
"""

import re
import ast
import os
from pathlib import Path
from .logger import log


class ValidationIssue:
    """Represents a validation issue with auto-fix suggestion."""
    
    def __init__(self, message: str, filename: str, line: int = None, 
                 fix_suggestion: str = None, auto_fixable: bool = False):
        self.message = message
        self.filename = filename
        self.line = line
        self.fix_suggestion = fix_suggestion
        self.auto_fixable = auto_fixable
    
    def __str__(self):
        loc = f"{self.filename}"
        if self.line:
            loc += f":{self.line}"
        
        result = f"[{loc}] {self.message}"
        if self.fix_suggestion:
            result += f"\n    💡 Fix: {self.fix_suggestion}"
        return result


class BlenderValidator:
    """
    Validates Blender addon code for common mistakes and convention violations.
    """
    
    # Blender naming conventions
    VALID_IDNAME_PATTERN = re.compile(r'^[a-z][a-z0-9_]*\.[a-z][a-z0-9_]*$')
    VALID_PANEL_IDNAME_PATTERN = re.compile(r'^[A-Z][A-Z0-9_]*_PT_[a-z][a-z0-9_]*$')
    VALID_OPERATOR_IDNAME_PATTERN = re.compile(r'^[A-Z][A-Z0-9_]*_OT_[a-z][a-z0-9_]*$')
    VALID_MENU_IDNAME_PATTERN = re.compile(r'^[A-Z][A-Z0-9_]*_MT_[a-z][a-z0-9_]*$')
    
    # Valid space types
    VALID_SPACE_TYPES = [
        'EMPTY', 'VIEW_3D', 'IMAGE_EDITOR', 'NODE_EDITOR', 'SEQUENCE_EDITOR',
        'CLIP_EDITOR', 'DOPESHEET_EDITOR', 'GRAPH_EDITOR', 'NLA_EDITOR',
        'TEXT_EDITOR', 'CONSOLE', 'INFO', 'TOPBAR', 'STATUSBAR', 'OUTLINER',
        'PROPERTIES', 'FILE_BROWSER', 'SPREADSHEET', 'PREFERENCES'
    ]
    
    # Valid region types
    VALID_REGION_TYPES = [
        'WINDOW', 'HEADER', 'CHANNELS', 'TEMPORARY', 'UI', 'TOOLS',
        'TOOL_PROPS', 'PREVIEW', 'HUD', 'NAVIGATION_BAR', 'EXECUTE',
        'FOOTER', 'TOOL_HEADER', 'XR'
    ]
    
    # Valid context modes for poll()
    VALID_CONTEXT_MODES = [
        'OBJECT', 'EDIT_MESH', 'EDIT_CURVE', 'EDIT_SURFACE', 'EDIT_TEXT',
        'EDIT_ARMATURE', 'EDIT_METABALL', 'EDIT_LATTICE', 'POSE',
        'SCULPT', 'PAINT_WEIGHT', 'PAINT_VERTEX', 'PAINT_TEXTURE',
        'PARTICLE', 'EDIT_GPENCIL', 'SCULPT_GPENCIL', 'PAINT_GPENCIL',
        'WEIGHT_GPENCIL', 'VERTEX_GPENCIL'
    ]
    
    @classmethod
    def validate_file(cls, filepath: str) -> tuple[bool, list[str]]:
        """
        Validate a single Python file for Blender conventions.
        
        Returns:
            (is_valid, list of issues)
        """
        issues = []
        
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except Exception as e:
            return False, [f"Cannot read file: {e}"]
        
        filename = os.path.basename(filepath)
        
        # Parse AST
        try:
            tree = ast.parse(content)
        except SyntaxError as e:
            return False, [f"Syntax error in {filename}: {e}"]
        
        # Find all class definitions
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                class_issues = cls._validate_class(node, content, filename)
                issues.extend(class_issues)
        
        # Check for common mistakes in raw content
        line_issues = cls._validate_lines(content, filename)
        issues.extend(line_issues)
        
        return len(issues) == 0, issues
    
    @classmethod
    def _validate_class(cls, node: ast.ClassDef, content: str, filename: str) -> list[str]:
        """Validate a class definition."""
        issues = []
        class_name = node.name
        
        # Detect class type from bases
        bases = [cls._get_base_name(base) for base in node.bases]
        
        is_operator = any('Operator' in b for b in bases)
        is_panel = any('Panel' in b for b in bases)
        is_menu = any('Menu' in b for b in bases)
        is_property_group = any('PropertyGroup' in b for b in bases)
        
        # Get class attributes
        attrs = cls._get_class_attributes(node)
        
        # Validate Operator
        if is_operator:
            issues.extend(cls._validate_operator(class_name, attrs, node, filename))
        
        # Validate Panel
        if is_panel:
            issues.extend(cls._validate_panel(class_name, attrs, node, filename))
        
        # Validate Menu
        if is_menu:
            issues.extend(cls._validate_menu(class_name, attrs, node, filename))
        
        return issues
    
    @classmethod
    def _validate_operator(cls, class_name: str, attrs: dict, node: ast.ClassDef, filename: str) -> list[str]:
        """Validate an Operator class."""
        issues = []
        
        # Suggest correct bl_idname based on class name
        suggested_idname = cls._suggest_bl_idname(class_name)
        
        # Check bl_idname
        if 'bl_idname' not in attrs:
            issues.append(f"[{filename}] Operator '{class_name}' missing bl_idname\n    💡 Fix: Add bl_idname = \"{suggested_idname}\"")
        else:
            bl_idname = attrs['bl_idname']
            if not cls.VALID_IDNAME_PATTERN.match(bl_idname):
                issues.append(f"[{filename}] Operator '{class_name}' has invalid bl_idname '{bl_idname}'.\n    💡 Fix: Change to bl_idname = \"{suggested_idname}\"")
        
        # Check bl_label
        if 'bl_label' not in attrs:
            suggested_label = class_name.replace('_OT_', ' ').replace('_', ' ').title()
            issues.append(f"[{filename}] Operator '{class_name}' missing bl_label\n    💡 Fix: Add bl_label = \"{suggested_label}\"")
        
        # Check class naming convention
        if not cls.VALID_OPERATOR_IDNAME_PATTERN.match(class_name):
            suggested_class = cls._suggest_class_name(class_name, 'OT')
            issues.append(f"[{filename}] Operator class '{class_name}' should follow pattern 'PREFIX_OT_name'\n    💡 Fix: Rename to {suggested_class}")
        
        # Check for execute method
        methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
        if 'execute' not in methods and 'invoke' not in methods and 'modal' not in methods:
            issues.append(f"[{filename}] Operator '{class_name}' missing execute(), invoke(), or modal() method\n    💡 Fix: Add:\n    def execute(self, context):\n        return {{'FINISHED'}}")
        
        # Check execute return value (basic check)
        for item in node.body:
            if isinstance(item, ast.FunctionDef) and item.name == 'execute':
                has_return = any(isinstance(n, ast.Return) for n in ast.walk(item))
                if not has_return:
                    issues.append(f"[{filename}] Operator '{class_name}'.execute() must return a set\n    💡 Fix: Add return {{'FINISHED'}} or return {{'CANCELLED'}}")
        
        return issues
    
    @classmethod
    def _suggest_bl_idname(cls, class_name: str) -> str:
        """Suggest a valid bl_idname based on class name."""
        # MESH_OT_my_operator -> mesh.my_operator
        if '_OT_' in class_name:
            parts = class_name.split('_OT_')
            return f"{parts[0].lower()}.{parts[1].lower()}"
        return f"object.{class_name.lower()}"
    
    @classmethod
    def _suggest_class_name(cls, class_name: str, type_code: str) -> str:
        """Suggest a valid class name."""
        # MyOperator -> OBJECT_OT_my_operator
        clean_name = class_name.replace('Operator', '').replace('Panel', '').replace('Menu', '')
        # Convert CamelCase to snake_case
        snake = re.sub(r'(?<!^)(?=[A-Z])', '_', clean_name).lower()
        return f"OBJECT_{type_code}_{snake}"
    
    @classmethod
    def _validate_panel(cls, class_name: str, attrs: dict, node: ast.ClassDef, filename: str) -> list[str]:
        """Validate a Panel class."""
        issues = []
        
        # Check bl_label
        if 'bl_label' not in attrs:
            suggested_label = class_name.replace('_PT_', ' ').replace('_', ' ').title()
            issues.append(f"[{filename}] Panel '{class_name}' missing bl_label\n    💡 Fix: Add bl_label = \"{suggested_label}\"")
        
        # Check bl_idname (optional but recommended)
        if 'bl_idname' in attrs:
            bl_idname = attrs['bl_idname']
            if not cls.VALID_PANEL_IDNAME_PATTERN.match(bl_idname):
                issues.append(f"[{filename}] Panel '{class_name}' has invalid bl_idname '{bl_idname}'.\n    💡 Fix: bl_idname should match class name or follow 'PREFIX_PT_name'")
        
        # Check class naming convention
        if '_PT_' not in class_name:
            suggested_class = cls._suggest_class_name(class_name, 'PT')
            issues.append(f"[{filename}] Panel class '{class_name}' should follow pattern 'PREFIX_PT_name'\n    💡 Fix: Rename to {suggested_class}")
        
        # Check bl_space_type
        if 'bl_space_type' not in attrs:
            issues.append(f"[{filename}] Panel '{class_name}' missing bl_space_type\n    💡 Fix: Add bl_space_type = 'VIEW_3D' (or other: {', '.join(cls.VALID_SPACE_TYPES[:5])}...)")
        else:
            space_type = attrs['bl_space_type']
            if space_type not in cls.VALID_SPACE_TYPES:
                issues.append(f"[{filename}] Panel '{class_name}' has invalid bl_space_type '{space_type}'.\n    💡 Fix: Use one of: {', '.join(cls.VALID_SPACE_TYPES[:5])}...")
        
        # Check bl_region_type
        if 'bl_region_type' not in attrs:
            issues.append(f"[{filename}] Panel '{class_name}' missing bl_region_type\n    💡 Fix: Add bl_region_type = 'UI' (for sidebar) or 'TOOLS' (for tool shelf)")
        else:
            region_type = attrs['bl_region_type']
            if region_type not in cls.VALID_REGION_TYPES:
                issues.append(f"[{filename}] Panel '{class_name}' has invalid bl_region_type '{region_type}'.\n    💡 Fix: Use one of: {', '.join(cls.VALID_REGION_TYPES[:5])}...")
        
        # Check for draw method
        methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
        if 'draw' not in methods:
            issues.append(f"[{filename}] Panel '{class_name}' missing draw() method\n    💡 Fix: Add:\n    def draw(self, context):\n        layout = self.layout\n        layout.label(text=\"Hello\")")
        
        return issues
    
    @classmethod
    def _validate_menu(cls, class_name: str, attrs: dict, node: ast.ClassDef, filename: str) -> list[str]:
        """Validate a Menu class."""
        issues = []
        
        # Check bl_label
        if 'bl_label' not in attrs:
            issues.append(f"[{filename}] Menu '{class_name}' missing bl_label")
        
        # Check class naming convention
        if '_MT_' not in class_name:
            issues.append(f"[{filename}] Menu class '{class_name}' should follow pattern 'PREFIX_MT_name'")
        
        # Check for draw method
        methods = [n.name for n in node.body if isinstance(n, ast.FunctionDef)]
        if 'draw' not in methods:
            issues.append(f"[{filename}] Menu '{class_name}' missing draw() method")
        
        return issues
    
    @classmethod
    def _validate_lines(cls, content: str, filename: str) -> list[str]:
        """Validate individual lines for common mistakes."""
        issues = []
        lines = content.split('\n')
        
        for i, line in enumerate(lines, 1):
            # Skip comments
            stripped = line.strip()
            if stripped.startswith('#'):
                continue
            
            # Check for common bpy.props mistakes
            if 'bpy.props.' in line and '=' in line:
                issues.extend(cls._validate_property_line(line, filename, i))
            
            # Check for register_class with instance instead of class
            if 'register_class(' in line and '()' in line.split('register_class')[1].split(')')[0]:
                issues.append(f"[{filename}:{i}] register_class() should receive class, not instance\n    💡 Fix: Use register_class(MyClass) not register_class(MyClass())")
            
            # Check for layout.operator without bl_idname
            if 'layout.operator(' in line:
                issues.extend(cls._validate_layout_operator(line, filename, i))
            
            # Check for context.object without null check
            if 'context.object.' in line and 'if context.object' not in content[:content.find(line)]:
                # Check if there's a null check nearby
                nearby_lines = '\n'.join(lines[max(0,i-5):i])
                if 'if context.object' not in nearby_lines and 'context.object is not None' not in nearby_lines:
                    issues.append(f"[{filename}:{i}] context.object might be None\n    💡 Fix: Add check: if context.object is not None:")
            
            # Check for hardcoded paths
            if ('C:\\' in line or '/home/' in line) and not stripped.startswith('#'):
                issues.append(f"[{filename}:{i}] Hardcoded path detected\n    💡 Fix: Use bpy.path.abspath('//relative/path') or os.path.join()")
            
            # Check for print statements (should use self.report or log)
            if 'print(' in line and not stripped.startswith('#'):
                issues.append(f"[{filename}:{i}] print() used instead of proper logging\n    💡 Fix: Use self.report({{'INFO'}}, 'message') in operators or log() from AUDIT.logger")
        
        return issues
    
    @classmethod
    def _validate_property_line(cls, line: str, filename: str, line_num: int) -> list[str]:
        """Validate bpy.props usage."""
        issues = []
        
        # Property types and their required/common parameters
        prop_types = {
            'StringProperty': ['name', 'default'],
            'IntProperty': ['name', 'default', 'min', 'max'],
            'FloatProperty': ['name', 'default', 'min', 'max'],
            'BoolProperty': ['name', 'default'],
            'EnumProperty': ['name', 'items'],
            'PointerProperty': ['name', 'type'],
            'CollectionProperty': ['name', 'type'],
            'FloatVectorProperty': ['name', 'size', 'default'],
            'IntVectorProperty': ['name', 'size', 'default'],
            'BoolVectorProperty': ['name', 'size', 'default'],
        }
        
        for prop_type, common_params in prop_types.items():
            if prop_type in line:
                # Check if property is called (has parentheses)
                if f'{prop_type}(' not in line:
                    issues.append(f"[{filename}:{line_num}] {prop_type} not called\n    💡 Fix: Add parentheses: {prop_type}(name=\"...\")")
                
                # Check for EnumProperty items
                if prop_type == 'EnumProperty' and 'items=' not in line and 'items =' not in line:
                    issues.append(f"[{filename}:{line_num}] EnumProperty missing 'items' parameter\n    💡 Fix: Add items=[(\"ID\", \"Name\", \"Description\"), ...]")
                
                # Check for PointerProperty/CollectionProperty type
                if prop_type in ['PointerProperty', 'CollectionProperty']:
                    if 'type=' not in line and 'type =' not in line:
                        issues.append(f"[{filename}:{line_num}] {prop_type} missing 'type' parameter\n    💡 Fix: Add type=YourPropertyGroup")
        
        return issues
    
    @classmethod
    def _validate_layout_operator(cls, line: str, filename: str, line_num: int) -> list[str]:
        """Validate layout.operator() calls."""
        issues = []
        
        # Extract operator idname from layout.operator("xxx")
        match = re.search(r'layout\.operator\(["\']([^"\']+)["\']', line)
        if match:
            op_idname = match.group(1)
            
            # Check if idname follows convention
            if not cls.VALID_IDNAME_PATTERN.match(op_idname):
                issues.append(f"[{filename}:{line_num}] Invalid operator idname '{op_idname}' in layout.operator()\n    💡 Fix: Use format 'category.operator_name' (lowercase)")
        
        return issues
    
    @classmethod
    def _get_base_name(cls, base) -> str:
        """Get the name of a base class from AST node."""
        if isinstance(base, ast.Name):
            return base.id
        elif isinstance(base, ast.Attribute):
            return base.attr
        return ''
    
    @classmethod
    def _get_class_attributes(cls, node: ast.ClassDef) -> dict:
        """Extract class-level attribute assignments."""
        attrs = {}
        for item in node.body:
            if isinstance(item, ast.Assign):
                for target in item.targets:
                    if isinstance(target, ast.Name):
                        # Try to get the value
                        if isinstance(item.value, ast.Constant):
                            attrs[target.id] = item.value.value
                        elif isinstance(item.value, ast.Str):  # Python 3.7 compatibility
                            attrs[target.id] = item.value.s
        return attrs
    
    @classmethod
    def validate_feature_directory(cls, feature_path: str) -> tuple[bool, list[str]]:
        """
        Validate all Python files in a feature directory.
        
        Returns:
            (is_valid, list of all issues)
        """
        all_issues = []
        feature_path = Path(feature_path)
        
        if not feature_path.exists():
            return False, [f"Feature path does not exist: {feature_path}"]
        
        for py_file in feature_path.rglob('*.py'):
            if '__pycache__' in str(py_file):
                continue
            
            is_valid, issues = cls.validate_file(str(py_file))
            all_issues.extend(issues)
        
        return len(all_issues) == 0, all_issues
    
    @classmethod
    def validate_all_modules(cls, modules_path: str = 'modules') -> tuple[bool, list[str]]:
        """
        Validate all modules in the modules directory.
        
        Returns:
            (is_valid, list of all issues)
        """
        all_issues = []
        modules_path = Path(modules_path)
        
        if not modules_path.exists():
            return True, []  # No modules to validate
        
        for module_dir in modules_path.iterdir():
            if module_dir.is_dir() and not module_dir.name.startswith('__'):
                is_valid, issues = cls.validate_feature_directory(str(module_dir))
                all_issues.extend(issues)
        
        if all_issues:
            log(f"Blender validation found {len(all_issues)} issues", 'WARNING', 'VALIDATOR')
        else:
            log("Blender validation passed", 'INFO', 'VALIDATOR')
        
        return len(all_issues) == 0, all_issues


def validate_before_build():
    """
    Run validation before building addon for distribution.
    Call this from create_addon.py
    """
    print("\n" + "=" * 60)
    print("  Running Blender API Validation...")
    print("=" * 60 + "\n")
    
    is_valid, issues = BlenderValidator.validate_all_modules()
    
    if issues:
        print(f"Found {len(issues)} issues:\n")
        for issue in issues:
            print(f"  ❌ {issue}")
        print()
        return False
    else:
        print("  ✅ All validations passed!\n")
        return True
