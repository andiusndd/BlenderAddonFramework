"""
Tests for Blender API Validator
"""

import pytest
import tempfile
import os
from pathlib import Path

from AUDIT.blender_validator import BlenderValidator


class TestOperatorValidation:
    """Test operator validation rules."""
    
    def test_valid_operator(self):
        """Valid operator should pass."""
        code = '''
import bpy

class MESH_OT_my_operator(bpy.types.Operator):
    """My Operator"""
    bl_idname = "mesh.my_operator"
    bl_label = "My Operator"
    
    def execute(self, context):
        return {'FINISHED'}
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert is_valid, f"Should be valid but got issues: {issues}"
    
    def test_missing_bl_idname(self):
        """Operator without bl_idname should fail."""
        code = '''
import bpy

class MESH_OT_my_operator(bpy.types.Operator):
    bl_label = "My Operator"
    
    def execute(self, context):
        return {'FINISHED'}
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('missing bl_idname' in issue for issue in issues)
    
    def test_invalid_bl_idname_format(self):
        """Operator with invalid bl_idname format should fail."""
        code = '''
import bpy

class MESH_OT_my_operator(bpy.types.Operator):
    bl_idname = "MyOperator"  # Wrong! Should be lowercase with dot
    bl_label = "My Operator"
    
    def execute(self, context):
        return {'FINISHED'}
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('invalid bl_idname' in issue for issue in issues)
    
    def test_missing_execute_method(self):
        """Operator without execute/invoke/modal should fail."""
        code = '''
import bpy

class MESH_OT_my_operator(bpy.types.Operator):
    bl_idname = "mesh.my_operator"
    bl_label = "My Operator"
    
    def some_other_method(self):
        pass
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('missing execute()' in issue for issue in issues)
    
    def test_wrong_class_naming(self):
        """Operator with wrong class naming should warn."""
        code = '''
import bpy

class MyOperator(bpy.types.Operator):  # Wrong! Should be PREFIX_OT_name
    bl_idname = "mesh.my_operator"
    bl_label = "My Operator"
    
    def execute(self, context):
        return {'FINISHED'}
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('PREFIX_OT_name' in issue for issue in issues)


class TestPanelValidation:
    """Test panel validation rules."""
    
    def test_valid_panel(self):
        """Valid panel should pass."""
        code = '''
import bpy

class VIEW3D_PT_my_panel(bpy.types.Panel):
    bl_label = "My Panel"
    bl_idname = "VIEW3D_PT_my_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'My Tab'
    
    def draw(self, context):
        layout = self.layout
        layout.label(text="Hello")
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert is_valid, f"Should be valid but got issues: {issues}"
    
    def test_missing_bl_space_type(self):
        """Panel without bl_space_type should fail."""
        code = '''
import bpy

class VIEW3D_PT_my_panel(bpy.types.Panel):
    bl_label = "My Panel"
    bl_region_type = 'UI'
    
    def draw(self, context):
        pass
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('missing bl_space_type' in issue for issue in issues)
    
    def test_invalid_space_type(self):
        """Panel with invalid bl_space_type should fail."""
        code = '''
import bpy

class VIEW3D_PT_my_panel(bpy.types.Panel):
    bl_label = "My Panel"
    bl_space_type = 'INVALID_TYPE'
    bl_region_type = 'UI'
    
    def draw(self, context):
        pass
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('invalid bl_space_type' in issue for issue in issues)
    
    def test_missing_draw_method(self):
        """Panel without draw method should fail."""
        code = '''
import bpy

class VIEW3D_PT_my_panel(bpy.types.Panel):
    bl_label = "My Panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('missing draw()' in issue for issue in issues)


class TestCommonMistakes:
    """Test detection of common coding mistakes."""
    
    def test_hardcoded_windows_path(self):
        """Hardcoded Windows path should be detected."""
        code = '''
import bpy

path = "C:\\Users\\test\\file.blend"
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('Hardcoded path' in issue for issue in issues)
    
    def test_hardcoded_linux_path(self):
        """Hardcoded Linux path should be detected."""
        code = '''
import bpy

path = "/home/user/file.blend"
'''
        with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
            f.write(code)
            f.flush()
            
            is_valid, issues = BlenderValidator.validate_file(f.name)
            os.unlink(f.name)
            
            assert not is_valid
            assert any('Hardcoded path' in issue for issue in issues)


class TestDirectoryValidation:
    """Test directory-level validation."""
    
    def test_validate_nonexistent_directory(self):
        """Nonexistent directory should fail gracefully."""
        is_valid, issues = BlenderValidator.validate_feature_directory('/nonexistent/path')
        
        assert not is_valid
        assert any('does not exist' in issue for issue in issues)
    
    def test_validate_empty_modules(self):
        """Empty modules directory should pass."""
        with tempfile.TemporaryDirectory() as tmpdir:
            is_valid, issues = BlenderValidator.validate_all_modules(tmpdir)
            
            assert is_valid
            assert len(issues) == 0
