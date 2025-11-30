import bpy
import time
import random
from AUDIT.logger import log
from SYSTEM.advanced_services.event_system import EventBus
from SYSTEM.advanced_services.async_tasks import AsyncTaskManager
from SYSTEM.base_services.preset_manager import PresetManager
from SYSTEM.advanced_services.i18n_manager import I18nManager
from SYSTEM.advanced_services.profiler import Profiler
from SYSTEM.advanced_services.resource_manager import ResourceManager
from SYSTEM.advanced_services.security import SecurityManager
from SYSTEM.base_services.feature_flags import FeatureFlagManager
from FEATURE.module_registry import ModuleRegistry
from SYSTEM.v2_services.ai_assistant import AIAssistant

# --- CORE & ADVANCED SERVICES DEMOS ---

class SHOWCASE_OT_demo_event(bpy.types.Operator):
    """Demonstrate Event System"""
    bl_idname = "showcase.demo_event"
    bl_label = "Fire Event"
    
    def execute(self, context):
        EventBus.publish(
            "showcase_event",
            data={"time": time.time(), "message": "Hello Event!"},
            sender="example_showcase"
        )
        self.report({'INFO'}, "Event fired! Check logs.")
        return {'FINISHED'}

class SHOWCASE_OT_demo_async(bpy.types.Operator):
    """Demonstrate Async Tasks"""
    bl_idname = "showcase.demo_async"
    bl_label = "Run Async Task"
    
    def execute(self, context):
        self.report({'INFO'}, "Starting 3s background task...")
        AsyncTaskManager.add_task(
            self.heavy_work,
            args=(3,),
            callback=self.on_complete
        )
        return {'FINISHED'}
    
    @staticmethod
    def heavy_work(seconds):
        time.sleep(seconds)
        return f"Finished waiting {seconds}s"
    
    @staticmethod
    def on_complete(result):
        log(f"Async task result: {result}", 'INFO', 'SHOWCASE')

class SHOWCASE_OT_demo_registry(bpy.types.Operator):
    """Demonstrate Registry Access"""
    bl_idname = "showcase.demo_registry"
    bl_label = "Call via Registry"
    
    def execute(self, context):
        feature = ModuleRegistry.get_feature("example_showcase")
        if feature:
            msg = feature.demo_method()
            self.report({'INFO'}, f"Registry returned: {msg}")
        else:
            self.report({'ERROR'}, "Feature not found in registry")
        return {'FINISHED'}

class SHOWCASE_OT_demo_logging(bpy.types.Operator):
    """Demonstrate Logging Levels"""
    bl_idname = "showcase.demo_logging"
    bl_label = "Test Logging"
    
    def execute(self, context):
        log("This is an INFO log", 'INFO', 'SHOWCASE')
        log("This is a WARNING log", 'WARNING', 'SHOWCASE')
        log("This is an ERROR log", 'ERROR', 'SHOWCASE')
        log("This is a DEBUG log", 'DEBUG', 'SHOWCASE')
        self.report({'INFO'}, "Logs generated. Check Debug Panel.")
        return {'FINISHED'}

class SHOWCASE_OT_demo_i18n(bpy.types.Operator):
    """Demonstrate I18N"""
    bl_idname = "showcase.demo_i18n"
    bl_label = "Test Translation"
    
    def execute(self, context):
        msg = I18nManager.get("welcome_message", "Welcome to Framework")
        self.report({'INFO'}, f"Translated: {msg}")
        return {'FINISHED'}

class SHOWCASE_OT_demo_profiler(bpy.types.Operator):
    """Demonstrate Profiler"""
    bl_idname = "showcase.demo_profiler"
    bl_label = "Profile Operation"
    
    def execute(self, context):
        with Profiler("Heavy Calculation"):
            # Simulate work
            x = 0
            for i in range(1000000):
                x += i
        self.report({'INFO'}, "Profiling complete. Check logs.")
        return {'FINISHED'}

class SHOWCASE_OT_demo_resource(bpy.types.Operator):
    """Demonstrate Resource Manager"""
    bl_idname = "showcase.demo_resource"
    bl_label = "Cache Resource"
    
    def execute(self, context):
        # Cache a large list
        data = [random.random() for _ in range(10000)]
        ResourceManager.cache_resource("random_data", data)
        
        cached = ResourceManager.get_resource("random_data")
        self.report({'INFO'}, f"Cached {len(cached)} items. Memory usage optimized.")
        return {'FINISHED'}

class SHOWCASE_OT_demo_security(bpy.types.Operator):
    """Demonstrate Security Check"""
    bl_idname = "showcase.demo_security"
    bl_label = "Security Scan"
    
    def execute(self, context):
        # Simulate scanning a script
        unsafe_code = "import os; os.system('rm -rf /')"
        is_safe = SecurityManager.validate_code(unsafe_code)
        
        if not is_safe:
            self.report({'WARNING'}, "Security Alert: Unsafe code detected!")
        else:
            self.report({'INFO'}, "Code is safe.")
        return {'FINISHED'}

class SHOWCASE_OT_demo_flags(bpy.types.Operator):
    """Demonstrate Feature Flags"""
    bl_idname = "showcase.demo_flags"
    bl_label = "Check Feature Flag"
    
    def execute(self, context):
        enabled = FeatureFlagManager.is_enabled("experimental_features")
        status = "ENABLED" if enabled else "DISABLED"
        self.report({'INFO'}, f"Experimental Features: {status}")
        return {'FINISHED'}

# --- v2.0 SERVICES DEMOS ---

class SHOWCASE_OT_demo_ai(bpy.types.Operator):
    """Demonstrate AI Assistant"""
    bl_idname = "showcase.demo_ai"
    bl_label = "AI Code Gen"
    
    def execute(self, context):
        desc = "Create a cube and scale it by 2"
        code = AIAssistant.generate_feature_from_description(desc)
        self.report({'INFO'}, "AI generated feature template. Check logs.")
        return {'FINISHED'}

# --- REMAINING SERVICES DEMOS ---

class SHOWCASE_OT_demo_transaction(bpy.types.Operator):
    """Demonstrate Transaction Manager"""
    bl_idname = "showcase.demo_transaction"
    bl_label = "Test Transaction"
    
    def execute(self, context):
        from SYSTEM.base_services.transaction_manager import TransactionManager
        
        # Start transaction
        tx = TransactionManager.begin_transaction("Demo Transaction")
        
        try:
            # Simulate operations
            log("Operation 1: Success", 'INFO', 'TRANS')
            
            # Simulate failure
            if random.random() > 0.5:
                raise Exception("Random failure simulation")
                
            log("Operation 2: Success", 'INFO', 'TRANS')
            tx.commit()
            self.report({'INFO'}, "Transaction Committed")
            
        except Exception as e:
            tx.rollback()
            self.report({'WARNING'}, f"Transaction Rolled Back: {e}")
            
        return {'FINISHED'}

class SHOWCASE_OT_demo_cloud(bpy.types.Operator):
    """Demonstrate Cloud Sync"""
    bl_idname = "showcase.demo_cloud"
    bl_label = "Check Updates"
    
    def execute(self, context):
        from SYSTEM.advanced_services.cloud_sync import CloudSyncManager
        
        def on_result(version):
            log(f"Latest version: {version}", 'INFO', 'CLOUD')
            
        CloudSyncManager.check_for_updates_async(callback=on_result)
        self.report({'INFO'}, "Checking for updates...")
        return {'FINISHED'}

class SHOWCASE_OT_demo_api_version(bpy.types.Operator):
    """Demonstrate API Versioning"""
    bl_idname = "showcase.demo_api_version"
    bl_label = "Check API Compat"
    
    def execute(self, context):
        from SYSTEM.base_services.api_versioning import APIVersionManager
        
        # Check compatibility
        is_compat = APIVersionManager.check_compatibility("1.0.0", "1.1.0")
        msg = "Compatible" if is_compat else "Incompatible"
        self.report({'INFO'}, f"API 1.0.0 vs 1.1.0: {msg}")
        return {'FINISHED'}

class SHOWCASE_OT_demo_settings(bpy.types.Operator):
    """Demonstrate Settings Access"""
    bl_idname = "showcase.demo_settings"
    bl_label = "Access Settings"
    
    def execute(self, context):
        # Access addon preferences
        prefs = context.preferences.addons[__package__.split('.')[0]].preferences
        
        if hasattr(prefs, "developer_mode"):
            self.report({'INFO'}, f"Developer Mode: {prefs.developer_mode}")
        else:
            self.report({'INFO'}, "Settings accessed via Context")
            
        return {'FINISHED'}

class SHOWCASE_OT_demo_preset(bpy.types.Operator):
    """Demonstrate Preset Manager"""
    bl_idname = "showcase.demo_preset"
    bl_label = "Save/Load Preset"
    
    def execute(self, context):
        # Save a preset
        preset_data = {
            "color": [1.0, 0.5, 0.2],
            "size": 2.5,
            "enabled": True
        }
        
        success = PresetManager.save_preset("example_showcase", "demo_preset", preset_data)
        
        if success:
            # Load it back
            loaded = PresetManager.load_preset("example_showcase", "demo_preset")
            self.report({'INFO'}, f"Preset saved and loaded: {loaded['size']}")
        else:
            self.report({'ERROR'}, "Failed to save preset")
            
        return {'FINISHED'}

class SHOWCASE_OT_demo_migration(bpy.types.Operator):
    """Demonstrate Migration Manager"""
    bl_idname = "showcase.demo_migration"
    bl_label = "Migrate Data"
    
    def execute(self, context):
        from SYSTEM.base_services.migration_manager import MigrationManager
        
        # Simulate migration from v1.0 to v1.1
        old_data = {"setting": "old_value"}
        new_data = MigrationManager.migrate_data(old_data, "1.0.0", "1.1.0")
        
        self.report({'INFO'}, f"Data migrated: {new_data}")
        return {'FINISHED'}

classes = (
    SHOWCASE_OT_demo_event,
    SHOWCASE_OT_demo_async,
    SHOWCASE_OT_demo_registry,
    SHOWCASE_OT_demo_logging,
    SHOWCASE_OT_demo_i18n,
    SHOWCASE_OT_demo_profiler,
    SHOWCASE_OT_demo_resource,
    SHOWCASE_OT_demo_security,
    SHOWCASE_OT_demo_flags,
    SHOWCASE_OT_demo_ai,
    SHOWCASE_OT_demo_transaction,
    SHOWCASE_OT_demo_cloud,
    SHOWCASE_OT_demo_api_version,
    SHOWCASE_OT_demo_settings,
    SHOWCASE_OT_demo_preset,
    SHOWCASE_OT_demo_migration,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
