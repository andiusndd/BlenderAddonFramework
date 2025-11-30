import time
import cProfile
import pstats
import io
from AUDIT.logger import log

class Profiler:
    """
    Performance Profiler
    - Measure execution time of functions
    - Generate performance reports
    """
    _active_profilers = {}
    
    @staticmethod
    def profile(func):
        """Decorator to profile a function"""
        def wrapper(*args, **kwargs):
            pr = cProfile.Profile()
            pr.enable()
            
            start_time = time.time()
            result = func(*args, **kwargs)
            end_time = time.time()
            
            pr.disable()
            
            # Log basic stats
            duration = (end_time - start_time) * 1000
            log(f"Function '{func.__name__}' took {duration:.2f}ms", 'DEBUG', 'PROFILER')
            
            # Optional: Dump detailed stats if slow
            if duration > 100: # 100ms threshold
                s = io.StringIO()
                ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
                ps.print_stats(10) # Top 10
                log(f"Slow function details:\n{s.getvalue()}", 'WARNING', 'PROFILER')
                
            return result
        return wrapper

    @staticmethod
    def start_session(name):
        """Start a manual profiling session"""
        pr = cProfile.Profile()
        pr.enable()
        Profiler._active_profilers[name] = pr
        log(f"Started profiling session: {name}", 'INFO', 'PROFILER')

    @staticmethod
    def stop_session(name):
        """Stop session and print results"""
        if name in Profiler._active_profilers:
            pr = Profiler._active_profilers.pop(name)
            pr.disable()
            
            s = io.StringIO()
            ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
            ps.print_stats(20)
            
            log(f"Profiling results for '{name}':\n{s.getvalue()}", 'INFO', 'PROFILER')
