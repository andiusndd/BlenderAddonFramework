import unittest
import sys
import bpy
from pathlib import Path
from AUDIT.logger import log

class TestFramework:
    """
    Enhanced Testing Framework (v1.1)
    - Auto-discover tests
    - Run tests for specific features
    - Generate coverage reports
    - UI integration
    """
    
    _test_results = []
    
    @staticmethod
    def discover_tests(feature_id=None):
        """
        Discover tests in modules/
        
        Args:
            feature_id: If specified, only discover tests for that feature
        
        Returns:
            TestSuite
        """
        loader = unittest.TestLoader()
        suite = unittest.TestSuite()
        
        modules_path = Path(__file__).parent.parent.parent / "modules"
        
        if feature_id:
            # Test specific feature
            test_dir = modules_path / feature_id / "tests"
            if test_dir.exists():
                discovered = loader.discover(str(test_dir), pattern='test_*.py')
                suite.addTests(discovered)
        else:
            # Test all features
            for feature_dir in modules_path.iterdir():
                if not feature_dir.is_dir() or feature_dir.name.startswith('__'):
                    continue
                
                test_dir = feature_dir / "tests"
                if test_dir.exists():
                    discovered = loader.discover(str(test_dir), pattern='test_*.py')
                    suite.addTests(discovered)
        
        return suite
    
    @staticmethod
    def run_tests(feature_id=None, verbosity=2):
        """
        Run tests for a specific feature or all features
        
        Args:
            feature_id: Feature to test (None = all)
            verbosity: Test output verbosity (0-2)
        
        Returns:
            bool: True if all tests passed
        """
        log(f"Running tests for: {feature_id or 'ALL'}", 'INFO', 'TEST')
        
        suite = TestFramework.discover_tests(feature_id)
        
        if suite.countTestCases() == 0:
            log("No tests found", 'WARNING', 'TEST')
            return True
        
        # Run tests
        runner = unittest.TextTestRunner(verbosity=verbosity)
        result = runner.run(suite)
        
        # Store results
        TestFramework._test_results.append({
            'feature': feature_id or 'ALL',
            'total': result.testsRun,
            'failures': len(result.failures),
            'errors': len(result.errors),
            'success': result.wasSuccessful()
        })
        
        if result.wasSuccessful():
            log(f"All {result.testsRun} tests passed!", 'INFO', 'TEST')
            return True
        else:
            log(f"Tests failed: {len(result.failures)} failures, {len(result.errors)} errors", 'ERROR', 'TEST')
            return False
    
    @staticmethod
    def get_test_results():
        """Get recent test results"""
        return TestFramework._test_results[-10:]  # Last 10 runs
    
    @staticmethod
    def run_coverage_analysis(feature_id=None):
        """
        Run tests with coverage analysis
        
        Requires: pip install coverage
        """
        try:
            import coverage
        except ImportError:
            log("Coverage module not installed. Run: pip install coverage", 'ERROR', 'TEST')
            return False
        
        log("Running coverage analysis...", 'INFO', 'TEST')
        
        # Start coverage
        cov = coverage.Coverage()
        cov.start()
        
        # Run tests
        success = TestFramework.run_tests(feature_id, verbosity=1)
        
        # Stop coverage
        cov.stop()
        cov.save()
        
        # Generate report
        log("Coverage Report:", 'INFO', 'TEST')
        cov.report()
        
        return success


# Blender Operators

class FRAMEWORK_OT_run_tests(bpy.types.Operator):
    """Run tests for all features"""
    bl_idname = "framework.run_tests"
    bl_label = "Run All Tests"
    
    def execute(self, context):
        if TestFramework.run_tests():
            self.report({'INFO'}, "All tests passed")
        else:
            self.report({'ERROR'}, "Some tests failed")
        return {'FINISHED'}


class FRAMEWORK_OT_run_coverage(bpy.types.Operator):
    """Run tests with coverage analysis"""
    bl_idname = "framework.run_coverage"
    bl_label = "Run Coverage Analysis"
    
    def execute(self, context):
        if TestFramework.run_coverage_analysis():
            self.report({'INFO'}, "Coverage analysis complete")
        else:
            self.report({'WARNING'}, "Coverage analysis failed or incomplete")
        return {'FINISHED'}


classes = (
    FRAMEWORK_OT_run_tests,
    FRAMEWORK_OT_run_coverage,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
