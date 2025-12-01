"""
Performance Profiler for Blender Addon Features
Đo và báo cáo performance của các features.
"""

import time
import functools
from typing import Callable, Dict, List, Any
from dataclasses import dataclass, field
from .logger import log


@dataclass
class ProfileResult:
    """Result of a profiled function call."""
    function_name: str
    execution_time: float  # seconds
    call_count: int = 1
    total_time: float = 0.0
    min_time: float = float('inf')
    max_time: float = 0.0
    
    def update(self, new_time: float):
        """Update stats with new execution time."""
        self.call_count += 1
        self.total_time += new_time
        self.min_time = min(self.min_time, new_time)
        self.max_time = max(self.max_time, new_time)
    
    @property
    def avg_time(self) -> float:
        return self.total_time / self.call_count if self.call_count > 0 else 0
    
    def __str__(self):
        return (f"{self.function_name}: "
                f"calls={self.call_count}, "
                f"avg={self.avg_time*1000:.2f}ms, "
                f"min={self.min_time*1000:.2f}ms, "
                f"max={self.max_time*1000:.2f}ms, "
                f"total={self.total_time*1000:.2f}ms")


class PerformanceProfiler:
    """
    Performance profiler for addon features.
    
    Usage:
        @PerformanceProfiler.profile
        def my_slow_function():
            ...
        
        # Or manually:
        with PerformanceProfiler.measure("my_operation"):
            ...
        
        # Get report:
        PerformanceProfiler.print_report()
    """
    
    _results: Dict[str, ProfileResult] = {}
    _enabled: bool = True
    _threshold_ms: float = 100.0  # Warn if execution > threshold
    
    @classmethod
    def enable(cls):
        """Enable profiling."""
        cls._enabled = True
        log("Performance profiling enabled", 'INFO', 'PROFILER')
    
    @classmethod
    def disable(cls):
        """Disable profiling."""
        cls._enabled = False
        log("Performance profiling disabled", 'INFO', 'PROFILER')
    
    @classmethod
    def set_threshold(cls, threshold_ms: float):
        """Set warning threshold in milliseconds."""
        cls._threshold_ms = threshold_ms
    
    @classmethod
    def clear(cls):
        """Clear all profiling results."""
        cls._results.clear()
    
    @classmethod
    def profile(cls, func: Callable) -> Callable:
        """
        Decorator to profile a function.
        
        Usage:
            @PerformanceProfiler.profile
            def my_function():
                ...
        """
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            if not cls._enabled:
                return func(*args, **kwargs)
            
            start = time.perf_counter()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                elapsed = time.perf_counter() - start
                cls._record(func.__qualname__, elapsed)
        
        return wrapper
    
    @classmethod
    def measure(cls, name: str):
        """
        Context manager to measure a code block.
        
        Usage:
            with PerformanceProfiler.measure("my_operation"):
                ...
        """
        return _ProfileContext(name, cls)
    
    @classmethod
    def _record(cls, name: str, elapsed: float):
        """Record a profiling result."""
        if name in cls._results:
            cls._results[name].update(elapsed)
        else:
            cls._results[name] = ProfileResult(
                function_name=name,
                execution_time=elapsed,
                total_time=elapsed,
                min_time=elapsed,
                max_time=elapsed
            )
        
        # Warn if slow
        if elapsed * 1000 > cls._threshold_ms:
            log(f"Slow execution: {name} took {elapsed*1000:.2f}ms (threshold: {cls._threshold_ms}ms)", 
                'WARNING', 'PROFILER')
    
    @classmethod
    def get_results(cls) -> Dict[str, ProfileResult]:
        """Get all profiling results."""
        return cls._results.copy()
    
    @classmethod
    def get_slow_functions(cls, threshold_ms: float = None) -> List[ProfileResult]:
        """Get functions that exceed threshold."""
        threshold = threshold_ms or cls._threshold_ms
        return [r for r in cls._results.values() if r.avg_time * 1000 > threshold]
    
    @classmethod
    def print_report(cls):
        """Print profiling report."""
        if not cls._results:
            print("No profiling data collected.")
            return
        
        print("\n" + "=" * 70)
        print("  PERFORMANCE PROFILING REPORT")
        print("=" * 70)
        
        # Sort by total time
        sorted_results = sorted(cls._results.values(), 
                               key=lambda r: r.total_time, reverse=True)
        
        print(f"\n{'Function':<40} {'Calls':>8} {'Avg(ms)':>10} {'Total(ms)':>12}")
        print("-" * 70)
        
        for result in sorted_results:
            print(f"{result.function_name:<40} {result.call_count:>8} "
                  f"{result.avg_time*1000:>10.2f} {result.total_time*1000:>12.2f}")
        
        # Warnings
        slow = cls.get_slow_functions()
        if slow:
            print(f"\n⚠️  {len(slow)} function(s) exceeded {cls._threshold_ms}ms threshold:")
            for r in slow:
                print(f"   - {r.function_name}: avg {r.avg_time*1000:.2f}ms")
        
        print()
    
    @classmethod
    def get_report_dict(cls) -> Dict[str, Any]:
        """Get report as dictionary (for JSON export)."""
        return {
            'functions': {
                name: {
                    'call_count': r.call_count,
                    'avg_time_ms': r.avg_time * 1000,
                    'min_time_ms': r.min_time * 1000,
                    'max_time_ms': r.max_time * 1000,
                    'total_time_ms': r.total_time * 1000,
                }
                for name, r in cls._results.items()
            },
            'threshold_ms': cls._threshold_ms,
            'slow_functions': [r.function_name for r in cls.get_slow_functions()]
        }


class _ProfileContext:
    """Context manager for profiling code blocks."""
    
    def __init__(self, name: str, profiler: type):
        self.name = name
        self.profiler = profiler
        self.start = None
    
    def __enter__(self):
        if self.profiler._enabled:
            self.start = time.perf_counter()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.profiler._enabled and self.start is not None:
            elapsed = time.perf_counter() - self.start
            self.profiler._record(self.name, elapsed)
        return False


# Convenience functions
def profile(func: Callable) -> Callable:
    """Shortcut decorator for profiling."""
    return PerformanceProfiler.profile(func)


def measure(name: str):
    """Shortcut context manager for measuring."""
    return PerformanceProfiler.measure(name)
