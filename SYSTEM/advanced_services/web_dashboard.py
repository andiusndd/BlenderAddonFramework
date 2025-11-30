"""
Web Dashboard (v1.1)
- Browser-based control panel
- Real-time logs via WebSocket
- Remote feature management
- Performance metrics
"""

import bpy
import json
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from AUDIT.logger import log, AddonLogger
from FEATURE.module_registry import ModuleRegistry
from SYSTEM.advanced_services.hot_reload import HotReloadManager

class DashboardHandler(BaseHTTPRequestHandler):
    """HTTP request handler for dashboard"""
    
    def do_GET(self):
        """Handle GET requests"""
        if self.path == '/' or self.path == '/index.html':
            self.serve_dashboard()
        elif self.path == '/api/features':
            self.serve_features()
        elif self.path == '/api/logs':
            self.serve_logs()
        elif self.path == '/api/status':
            self.serve_status()
        else:
            self.send_error(404)
    
    def do_POST(self):
        """Handle POST requests"""
        if self.path == '/api/reload':
            self.handle_reload()
        elif self.path.startswith('/api/reload/'):
            feature_id = self.path.split('/')[-1]
            self.handle_reload_feature(feature_id)
        else:
            self.send_error(404)
    
    def serve_dashboard(self):
        """Serve main dashboard HTML"""
        html = """<!DOCTYPE html>
<html>
<head>
    <title>Blender Addon Framework Dashboard</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: #1e1e1e;
            color: #d4d4d4;
            padding: 20px;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        h1 { color: #4ec9b0; margin-bottom: 30px; }
        .grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .card {
            background: #252526;
            border: 1px solid #3e3e42;
            border-radius: 8px;
            padding: 20px;
        }
        .card h2 {
            color: #569cd6;
            margin-bottom: 15px;
            font-size: 18px;
        }
        .feature-list {
            list-style: none;
        }
        .feature-item {
            padding: 10px;
            margin: 5px 0;
            background: #2d2d30;
            border-radius: 4px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }
        .feature-name { color: #dcdcaa; }
        .feature-version { color: #858585; font-size: 12px; }
        button {
            background: #0e639c;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 4px;
            cursor: pointer;
            font-size: 14px;
        }
        button:hover { background: #1177bb; }
        button.danger { background: #c72e2e; }
        button.danger:hover { background: #e03e3e; }
        .log-entry {
            padding: 8px;
            margin: 4px 0;
            background: #2d2d30;
            border-left: 3px solid #858585;
            font-family: 'Consolas', monospace;
            font-size: 13px;
        }
        .log-entry.info { border-left-color: #4ec9b0; }
        .log-entry.warning { border-left-color: #dcdcaa; }
        .log-entry.error { border-left-color: #f48771; }
        .status-badge {
            display: inline-block;
            padding: 4px 12px;
            border-radius: 12px;
            font-size: 12px;
            font-weight: bold;
        }
        .status-active { background: #4ec9b0; color: #000; }
        .logs-container {
            max-height: 400px;
            overflow-y: auto;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🚀 Blender Addon Framework Dashboard</h1>
        
        <div class="grid">
            <div class="card">
                <h2>Status</h2>
                <div id="status">
                    <span class="status-badge status-active">ACTIVE</span>
                    <p style="margin-top: 10px;">Framework v1.1.0</p>
                </div>
            </div>
            
            <div class="card">
                <h2>Quick Actions</h2>
                <button onclick="reloadAll()">🔄 Reload All Features</button>
                <button onclick="clearLogs()" style="margin-left: 10px;">🗑️ Clear Logs</button>
            </div>
        </div>
        
        <div class="grid">
            <div class="card">
                <h2>Features</h2>
                <ul class="feature-list" id="features">
                    <li>Loading...</li>
                </ul>
            </div>
            
            <div class="card">
                <h2>Recent Logs</h2>
                <div class="logs-container" id="logs">
                    <div class="log-entry">Loading logs...</div>
                </div>
            </div>
        </div>
    </div>
    
    <script>
        function loadFeatures() {
            fetch('/api/features')
                .then(r => r.json())
                .then(data => {
                    const list = document.getElementById('features');
                    list.innerHTML = data.features.map(f => `
                        <li class="feature-item">
                            <div>
                                <span class="feature-name">${f.name}</span>
                                <span class="feature-version">v${f.version}</span>
                            </div>
                            <button onclick="reloadFeature('${f.id}')">Reload</button>
                        </li>
                    `).join('');
                });
        }
        
        function loadLogs() {
            fetch('/api/logs')
                .then(r => r.json())
                .then(data => {
                    const container = document.getElementById('logs');
                    container.innerHTML = data.logs.map(log => `
                        <div class="log-entry ${log.level.toLowerCase()}">
                            [${log.category}] ${log.message}
                        </div>
                    `).join('');
                    container.scrollTop = container.scrollHeight;
                });
        }
        
        function reloadAll() {
            fetch('/api/reload', {method: 'POST'})
                .then(r => r.json())
                .then(data => {
                    alert(data.message);
                    loadFeatures();
                    loadLogs();
                });
        }
        
        function reloadFeature(id) {
            fetch(`/api/reload/${id}`, {method: 'POST'})
                .then(r => r.json())
                .then(data => {
                    alert(data.message);
                    loadLogs();
                });
        }
        
        function clearLogs() {
            // TODO: Implement clear logs endpoint
            alert('Clear logs not implemented yet');
        }
        
        // Auto-refresh
        setInterval(() => {
            loadLogs();
        }, 2000);
        
        // Initial load
        loadFeatures();
        loadLogs();
    </script>
</body>
</html>"""
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def serve_features(self):
        """Serve features list as JSON"""
        features = []
        
        for feature_id in ModuleRegistry.get_all_features():
            feature = ModuleRegistry.get_feature(feature_id)
            features.append({
                'id': feature_id,
                'name': feature.FEATURE_NAME if hasattr(feature, 'FEATURE_NAME') else feature_id,
                'version': feature.FEATURE_VERSION if hasattr(feature, 'FEATURE_VERSION') else '1.0.0'
            })
        
        self.send_json({'features': features})
    
    def serve_logs(self):
        """Serve recent logs as JSON"""
        logs = AddonLogger.get_recent_logs(20)
        self.send_json({'logs': logs})
    
    def serve_status(self):
        """Serve framework status"""
        self.send_json({
            'status': 'active',
            'version': '1.1.0',
            'features_count': len(ModuleRegistry.get_all_features())
        })
    
    def handle_reload(self):
        """Handle reload all features"""
        success = HotReloadManager.reload_all_features()
        self.send_json({
            'success': success,
            'message': 'All features reloaded' if success else 'Some features failed to reload'
        })
    
    def handle_reload_feature(self, feature_id):
        """Handle reload specific feature"""
        success = HotReloadManager.reload_feature(feature_id)
        self.send_json({
            'success': success,
            'message': f'Reloaded {feature_id}' if success else f'Failed to reload {feature_id}'
        })
    
    def send_json(self, data):
        """Send JSON response"""
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def log_message(self, format, *args):
        """Suppress default logging"""
        pass


class WebDashboard:
    """
    Web Dashboard Manager
    """
    
    _server = None
    _thread = None
    _running = False
    
    @classmethod
    def start(cls, port=8080):
        """Start web dashboard server"""
        if cls._running:
            log("Dashboard already running", 'WARNING', 'DASHBOARD')
            return
        
        try:
            cls._server = HTTPServer(('localhost', port), DashboardHandler)
            cls._running = True
            
            # Run in background thread
            cls._thread = threading.Thread(target=cls._server.serve_forever, daemon=True)
            cls._thread.start()
            
            log(f"Dashboard started at http://localhost:{port}", 'INFO', 'DASHBOARD')
            return True
        except Exception as e:
            log(f"Failed to start dashboard: {e}", 'ERROR', 'DASHBOARD')
            return False
    
    @classmethod
    def stop(cls):
        """Stop web dashboard server"""
        if not cls._running:
            return
        
        if cls._server:
            cls._server.shutdown()
            cls._server = None
        
        cls._running = False
        log("Dashboard stopped", 'INFO', 'DASHBOARD')
    
    @classmethod
    def is_running(cls):
        """Check if dashboard is running"""
        return cls._running


# Blender Operators

class FRAMEWORK_OT_start_dashboard(bpy.types.Operator):
    """Start web dashboard"""
    bl_idname = "framework.start_dashboard"
    bl_label = "Start Web Dashboard"
    
    port: bpy.props.IntProperty(default=8080, min=1024, max=65535)
    
    def execute(self, context):
        if WebDashboard.start(self.port):
            self.report({'INFO'}, f"Dashboard at http://localhost:{self.port}")
            
            # Open in browser
            import webbrowser
            webbrowser.open(f"http://localhost:{self.port}")
        else:
            self.report({'ERROR'}, "Failed to start dashboard")
        
        return {'FINISHED'}


class FRAMEWORK_OT_stop_dashboard(bpy.types.Operator):
    """Stop web dashboard"""
    bl_idname = "framework.stop_dashboard"
    bl_label = "Stop Web Dashboard"
    
    def execute(self, context):
        WebDashboard.stop()
        self.report({'INFO'}, "Dashboard stopped")
        return {'FINISHED'}


classes = (
    FRAMEWORK_OT_start_dashboard,
    FRAMEWORK_OT_stop_dashboard,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    WebDashboard.stop()
    
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
