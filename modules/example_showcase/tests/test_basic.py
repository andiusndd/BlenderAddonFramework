import unittest
from .. import Feature

class TestShowcase(unittest.TestCase):
    def test_feature_metadata(self):
        """Test feature metadata is correct"""
        self.assertEqual(Feature.FEATURE_ID, "example_showcase")
        self.assertEqual(Feature.FEATURE_VERSION, "1.1.0")
        
    def test_demo_method(self):
        """Test demo method"""
        self.assertEqual(Feature.demo_method(), "Hello from Registry!")

if __name__ == '__main__':
    unittest.main()
