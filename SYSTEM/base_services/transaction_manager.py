from AUDIT.logger import log

class TransactionManager:
    """
    Undo/Redo System for Cross-Feature Operations
    - Record state snapshots
    - Rollback changes on error
    """
    
    _history = []
    _max_history = 50
    
    @classmethod
    def begin_transaction(cls, name):
        """Start a new transaction"""
        log(f"Transaction started: {name}", 'DEBUG', 'TRANS')
        # In a real implementation, this would snapshot relevant data
        return Transaction(name)
        
class Transaction:
    def __init__(self, name):
        self.name = name
        self.operations = []
        
    def add_operation(self, undo_func, redo_func):
        self.operations.append((undo_func, redo_func))
        
    def commit(self):
        log(f"Transaction committed: {self.name}", 'DEBUG', 'TRANS')
        
    def rollback(self):
        log(f"Rolling back transaction: {self.name}", 'WARNING', 'TRANS')
        for undo_func, _ in reversed(self.operations):
            try:
                undo_func()
            except Exception as e:
                log(f"Error during rollback: {e}", 'ERROR', 'TRANS')
