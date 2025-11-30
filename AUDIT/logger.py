import logging
import sys

class AddonLogger:
    """
    Centralized Logging System
    - Singleton pattern
    - Console output (colored/formatted)
    - History tracking for Debug UI
    """
    _instance = None
    
    def __init__(self):
        self.logger = logging.getLogger("BlenderAddonFramework")
        self.logger.setLevel(logging.DEBUG)
        self.formatter = logging.Formatter('[%(name)s] [%(levelname)s] %(message)s')
        
        # Avoid adding multiple handlers if reloaded
        if not self.logger.handlers:
            self._setup_handlers()
            
        self.log_history = [] # Store recent logs for UI
        
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls._instance = AddonLogger()
        return cls._instance
    
    def _setup_handlers(self):
        # Console Handler
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(logging.DEBUG)
        ch.setFormatter(self.formatter)
        self.logger.addHandler(ch)
        
    def log(self, message, level='INFO', category='GENERAL'):
        """
        Log a message with category
        Levels: DEBUG, INFO, WARNING, ERROR
        """
        full_msg = f"[{category}] {message}"
        
        if level == 'DEBUG':
            self.logger.debug(full_msg)
        elif level == 'INFO':
            self.logger.info(full_msg)
        elif level == 'WARNING':
            self.logger.warning(full_msg)
        elif level == 'ERROR':
            self.logger.error(full_msg)
            
        # Store for UI (keep last 100)
        self.log_history.append({
            'level': level,
            'message': message,
            'category': category
        })
        if len(self.log_history) > 100:
            self.log_history.pop(0)

    @staticmethod
    def get_recent_logs(limit=50):
        return AddonLogger.get_instance().log_history[-limit:]

    @staticmethod
    def clear_logs():
        AddonLogger.get_instance().log_history.clear()

# Global helper
def log(message, level='INFO', category='GENERAL'):
    AddonLogger.get_instance().log(message, level, category)
