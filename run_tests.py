#!/usr/bin/env python
"""
Test runner script that mocks bpy before running pytest.
Run this script instead of pytest directly.
"""

import sys
from pathlib import Path
from unittest.mock import MagicMock

# Mock bpy FIRST before any imports
bpy_mock = MagicMock()
bpy_mock.utils.user_resource.return_value = "/tmp/blender_test"
bpy_mock.types = MagicMock()
bpy_mock.props = MagicMock()
sys.modules['bpy'] = bpy_mock

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

# Now import and run pytest
import pytest

if __name__ == "__main__":
    # Run pytest with any command line arguments
    sys.exit(pytest.main(sys.argv[1:] + ["TESTS/"]))
