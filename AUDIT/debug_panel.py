import bpy
from .logger import AddonLogger, log

class FRAMEWORK_OT_clear_logs(bpy.types.Operator):
    """Clear all framework logs"""
    bl_idname = "framework.clear_logs"
    bl_label = "Clear Logs"
    
    def execute(self, context):
        AddonLogger.clear_logs()
        return {'FINISHED'}

class FRAMEWORK_PT_debug_panel(bpy.types.Panel):
    """
    Debug Panel
    - View logs
    - Check system health
    """
    bl_label = "Framework Debug"
    bl_idname = "FRAMEWORK_PT_debug_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Framework'
    bl_order = 100 # Bottom
    
    def draw(self, context):
        # Lazy import to avoid circular dependency
        from CORE.icons import Icons
        
        layout = self.layout
        
        # Actions
        row = layout.row()
        row.operator("framework.clear_logs", icon=Icons.ACTION_TRASH)
        
        # Log Viewer
        box = layout.box()
        box.label(text="Recent Logs:", icon='TEXT')
        
        logs = AddonLogger.get_recent_logs(10)
        if not logs:
            box.label(text="No logs", icon=Icons.STATUS_INFO)
        
        for log_entry in reversed(logs):
            row = box.row()
            row.alignment = 'LEFT'
            
            # Icon based on level
            icon = Icons.LOG_INFO
            if log_entry['level'] == 'ERROR': icon = Icons.LOG_ERROR
            elif log_entry['level'] == 'WARNING': icon = Icons.LOG_WARNING
            elif log_entry['level'] == 'DEBUG': icon = Icons.LOG_DEBUG
            
            # Format: [CATEGORY] Message
            msg = f"[{log_entry['category']}] {log_entry['message']}"
            row.label(text=msg, icon=icon)
        
        # Hot-Reload Section
        layout.separator()
        box = layout.box()
        box.label(text="Hot-Reload (v1.1)", icon='FILE_REFRESH')
        
        row = box.row()
        row.operator("framework.hot_reload_all", text="Reload All Features")
        
        row = box.row()
        row.operator("framework.toggle_watch", text="Toggle File Watch")
        
        # Testing Section
        layout.separator()
        box = layout.box()
        box.label(text="Testing (v1.1)", icon='EXPERIMENTAL')
        
        row = box.row()
        row.operator("framework.run_tests", text="Run All Tests")
        
        row = box.row()
        row.operator("framework.run_coverage", text="Coverage Analysis")
        
        # Dependency Graph
        layout.separator()
        box = layout.box()
        box.label(text="Dependency Analysis", icon='OUTLINER')
        
        row = box.row()
        row.operator("framework.check_circular_deps", text="Check Circular Deps")
        
        row = box.row()
        row.operator("framework.export_graph_html", text="Export Graph (HTML)")
        
        # Web Dashboard
        layout.separator()
        box = layout.box()
        box.label(text="Web Dashboard", icon='URL')
        
        row = box.row()
        row.operator("framework.start_dashboard", text="Start Dashboard")
        row.operator("framework.stop_dashboard", text="Stop")
        
        # Audit
        layout.separator()
        box = layout.box()
        box.label(text="Health Audit", icon='HEART')
        row = box.row()
        row.operator("framework.run_audit", text="Run Full Audit", icon='CHECKBOX_HLT')

class FRAMEWORK_OT_run_audit(bpy.types.Operator):
    """Run comprehensive system audit"""
    bl_idname = "framework.run_audit"
    bl_label = "Run Audit"
    
    def execute(self, context):
        from FEATURE.module_registry import ModuleRegistry
        from AUDIT.feature_auditor import FeatureAuditor
        
        features = ModuleRegistry.get_all_features()
        features_map = {fid: ModuleRegistry.get_feature(fid) for fid in features}
        
        is_healthy, issues = FeatureAuditor.audit_loaded_features(features_map)
        
        if is_healthy:
            self.report({'INFO'}, "Audit Passed: System Healthy")
        else:
            self.report({'WARNING'}, f"Audit Failed: {len(issues)} issues found. Check logs.")
            
        return {'FINISHED'}

classes = (
    FRAMEWORK_OT_clear_logs,
    FRAMEWORK_PT_debug_panel,
    FRAMEWORK_OT_run_audit,
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)

def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

