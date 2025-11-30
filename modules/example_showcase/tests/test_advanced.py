import unittest
from SYSTEM.advanced_services.event_system import EventBus
from SYSTEM.advanced_services.resource_manager import ResourceManager
from SYSTEM.advanced_services.security import SecurityManager
from SYSTEM.advanced_services.i18n_manager import I18nManager

class TestAdvancedFeatures(unittest.TestCase):
    
    def test_resource_manager(self):
        """Test resource caching"""
        data = {"key": "value"}
        ResourceManager.cache_resource("test_data", data)
        self.assertEqual(ResourceManager.get_resource("test_data"), data)
        
    def test_security_manager(self):
        """Test security validation"""
        safe_code = "print('Hello')"
        unsafe_code = "import os; os.system('rm -rf /')"
        
        self.assertTrue(SecurityManager.validate_code(safe_code))
        self.assertFalse(SecurityManager.validate_code(unsafe_code))
        
    def test_i18n_manager(self):
        """Test translation fallback"""
        # Assuming "unknown_key" doesn't exist, should return default
        msg = I18nManager.get("unknown_key", "Default")
        self.assertEqual(msg, "Default")
        
    def test_event_system(self):
        """Test event subscription"""
        self.received = False
        
        def callback(data):
            self.received = True
            
        EventBus.subscribe("test_event", callback)
        EventBus.publish("test_event", {})
        
        self.assertTrue(self.received)

if __name__ == '__main__':
    unittest.main()
