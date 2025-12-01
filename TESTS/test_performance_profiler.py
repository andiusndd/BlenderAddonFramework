"""
Tests for Performance Profiler
"""

import pytest
import time
import sys
from pathlib import Path
from unittest.mock import MagicMock

# Mock bpy before imports
if 'bpy' not in sys.modules:
    sys.modules['bpy'] = MagicMock()

# Add project root to path
project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))

from AUDIT.performance_profiler import PerformanceProfiler, profile, measure


class TestPerformanceProfiler:
    """Test performance profiler functionality."""
    
    def setup_method(self):
        """Clear profiler before each test."""
        PerformanceProfiler.clear()
        PerformanceProfiler.enable()
    
    def test_profile_decorator(self):
        """Test @profile decorator records execution time."""
        @profile
        def slow_function():
            time.sleep(0.01)  # 10ms
            return "done"
        
        result = slow_function()
        
        assert result == "done"
        results = PerformanceProfiler.get_results()
        assert 'slow_function' in str(results)
        assert len(results) == 1
    
    def test_measure_context_manager(self):
        """Test measure() context manager."""
        with measure("my_operation"):
            time.sleep(0.01)
        
        results = PerformanceProfiler.get_results()
        assert "my_operation" in results
        assert results["my_operation"].call_count == 1
    
    def test_multiple_calls(self):
        """Test profiler tracks multiple calls."""
        @profile
        def quick_function():
            pass
        
        for _ in range(5):
            quick_function()
        
        results = PerformanceProfiler.get_results()
        func_result = list(results.values())[0]
        assert func_result.call_count == 5
    
    def test_min_max_tracking(self):
        """Test min/max time tracking."""
        @profile
        def variable_function(sleep_time):
            time.sleep(sleep_time)
        
        variable_function(0.01)  # 10ms
        variable_function(0.02)  # 20ms
        variable_function(0.005) # 5ms
        
        results = PerformanceProfiler.get_results()
        func_result = list(results.values())[0]
        
        assert func_result.min_time < func_result.max_time
        assert func_result.min_time >= 0.005
        assert func_result.max_time >= 0.02
    
    def test_disabled_profiler(self):
        """Test profiler can be disabled."""
        PerformanceProfiler.disable()
        
        @profile
        def some_function():
            return "result"
        
        result = some_function()
        
        assert result == "result"
        assert len(PerformanceProfiler.get_results()) == 0
    
    def test_slow_function_detection(self):
        """Test detection of slow functions."""
        PerformanceProfiler.set_threshold(5.0)  # 5ms threshold
        
        @profile
        def slow_function():
            time.sleep(0.01)  # 10ms - should be flagged
        
        slow_function()
        
        slow = PerformanceProfiler.get_slow_functions(5.0)
        assert len(slow) == 1
    
    def test_clear_results(self):
        """Test clearing profiler results."""
        @profile
        def some_function():
            pass
        
        some_function()
        assert len(PerformanceProfiler.get_results()) == 1
        
        PerformanceProfiler.clear()
        assert len(PerformanceProfiler.get_results()) == 0
    
    def test_report_dict(self):
        """Test getting report as dictionary."""
        @profile
        def test_function():
            time.sleep(0.001)
        
        test_function()
        
        report = PerformanceProfiler.get_report_dict()
        
        assert 'functions' in report
        assert 'threshold_ms' in report
        assert 'slow_functions' in report
