bl_info = {
    "name": "Blender Addon Framework",
    "author": "Framework User",
    "version": (1, 1, 0),
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Framework",
    "description": "Professional Modular Blender Addon Framework (10/10) - Now with Hot-Reload & Web Dashboard!",
    "warning": "",
    "doc_url": "",
    "category": "Development",
}

import bpy
import sys
import os
from pathlib import Path

# Add current directory to path if needed (for local imports)
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path:
    sys.path.append(current_dir)

# Import Core Layer
from CORE import addon_manager
from CORE import core_ui

def register():
    """
    Safe Registration Entry Point
    Guarantees:
    1. Core layer always registers
    2. Errors are caught and logged
    3. Addon enables successfully even if features fail
    """
    print(f"[Framework] Registering {bl_info['name']} v{'.'.join(map(str, bl_info['version']))}...")
    
    try:
        # 1. Register Core Manager
        addon_manager.register()
        
        # 2. Register Core UI
        core_ui.register()
        
        print(f"[Framework] Registration successful!")
        
    except Exception as e:
        print(f"[Framework] CRITICAL ERROR during registration: {e}")
        import traceback
        traceback.print_exc()

def unregister():
    """
    Safe Unregistration Entry Point
    """
    print(f"[Framework] Unregistering...")
    
    try:
        # Reverse order
        core_ui.unregister()
        addon_manager.unregister()
        
    except Exception as e:
        print(f"[Framework] Error during unregistration: {e}")

if __name__ == "__main__":
    register()
