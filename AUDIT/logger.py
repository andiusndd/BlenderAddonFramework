"""
Centralized Logging System.
Singleton pattern with console output and history tracking for Debug UI.
"""

from __future__ import annotations
import logging
import sys
from typing import ClassVar, Optional


class LogEntry:
    """Type definition for log entries."""
    level: str
    message: str
    category: str


class AddonLogger:
    """
    Centralized Logging System
    - Singleton pattern
    - Console output (colored/formatted)
    - History tracking for Debug UI
    """
    _instance: ClassVar[Optional[AddonLogger]] = None
    
    def __init__(self) -> None:
        self.logger: logging.Logger = logging.getLogger("BlenderAddonFramework")
        self.logger.setLevel(logging.DEBUG)
        self.formatter: logging.Formatter = logging.Formatter('[%(name)s] [%(levelname)s] %(message)s')
        
        # Avoid adding multiple handlers if reloaded
        if not self.logger.handlers:
            self._setup_handlers()
            
        self.log_history: list[dict[str, str]] = []  # Store recent logs for UI
        
    @classmethod
    def get_instance(cls) -> AddonLogger:
        """Get the singleton instance of AddonLogger."""
        if cls._instance is None:
            cls._instance = AddonLogger()
        return cls._instance
    
    def _setup_handlers(self) -> None:
        """Set up logging handlers."""
        # Console Handler
        ch = logging.StreamHandler(sys.stdout)
        ch.setLevel(logging.DEBUG)
        ch.setFormatter(self.formatter)
        self.logger.addHandler(ch)
        
    def log(self, message: str, level: str = 'INFO', category: str = 'GENERAL') -> None:
        """
        Log a message with category.
        
        Args:
            message: The message to log
            level: Log level ('DEBUG', 'INFO', 'WARNING', 'ERROR')
            category: Feature/module name for filtering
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
    def get_recent_logs(limit: int = 50) -> list[dict[str, str]]:
        """
        Get recent log entries.
        
        Args:
            limit: Maximum number of entries to return
            
        Returns:
            List of log entry dicts with 'level', 'message', 'category' keys
        """
        return AddonLogger.get_instance().log_history[-limit:]

    @staticmethod
    def clear_logs() -> None:
        """Clear the log history."""
        AddonLogger.get_instance().log_history.clear()


def log(message: str, level: str = 'INFO', category: str = 'GENERAL') -> None:
    """
    Global helper function for logging.
    
    Args:
        message: The message to log
        level: Log level ('DEBUG', 'INFO', 'WARNING', 'ERROR')
        category: Feature/module name for filtering
    """
    AddonLogger.get_instance().log(message, level, category)
