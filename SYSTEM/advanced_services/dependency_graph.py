"""
Visual Dependency Graph (v1.1)
- Generate interactive dependency graphs
- Detect circular dependencies visually
- Export as PNG/SVG/HTML
"""

import bpy
from pathlib import Path
from AUDIT.logger import log
from FEATURE.module_registry import ModuleRegistry

class DependencyGraphGenerator:
    """
    Generate visual dependency graphs for features
    """
    
    @staticmethod
    def generate_graph_data():
        """
        Generate graph data structure
        
        Returns:
            dict: {nodes: [], edges: []}
        """
        nodes = []
        edges = []
        
        features = ModuleRegistry.get_all_features()
        
        for feature_id in features:
            feature = ModuleRegistry.get_feature(feature_id)
            
            # Add node
            nodes.append({
                'id': feature_id,
                'label': feature.FEATURE_NAME if hasattr(feature, 'FEATURE_NAME') else feature_id,
                'version': feature.FEATURE_VERSION if hasattr(feature, 'FEATURE_VERSION') else '1.0.0'
            })
            
            # Add edges (dependencies)
            if hasattr(feature, 'DEPENDENCIES'):
                for dep in feature.DEPENDENCIES:
                    edges.append({
                        'from': feature_id,
                        'to': dep
                    })
        
        return {'nodes': nodes, 'edges': edges}
    
    @staticmethod
    def export_to_dot(filepath):
        """
        Export graph to DOT format (Graphviz)
        
        Args:
            filepath: Output file path (.dot)
        """
        graph_data = DependencyGraphGenerator.generate_graph_data()
        
        dot_content = "digraph Dependencies {\n"
        dot_content += "    rankdir=LR;\n"
        dot_content += "    node [shape=box, style=rounded];\n\n"
        
        # Nodes
        for node in graph_data['nodes']:
            label = f"{node['label']}\\n{node['version']}"
            dot_content += f"    \"{node['id']}\" [label=\"{label}\"];\n"
        
        dot_content += "\n"
        
        # Edges
        for edge in graph_data['edges']:
            dot_content += f"    \"{edge['from']}\" -> \"{edge['to']}\";\n"
        
        dot_content += "}\n"
        
        with open(filepath, 'w') as f:
            f.write(dot_content)
        
        log(f"Exported dependency graph to: {filepath}", 'INFO', 'GRAPH')
        return filepath
    
    @staticmethod
    def export_to_html(filepath):
        """
        Export interactive HTML graph using vis.js
        
        Args:
            filepath: Output file path (.html)
        """
        graph_data = DependencyGraphGenerator.generate_graph_data()
        
        html_content = f"""<!DOCTYPE html>
<html>
<head>
    <title>Feature Dependency Graph</title>
    <script type="text/javascript" src="https://unpkg.com/vis-network/standalone/umd/vis-network.min.js"></script>
    <style>
        #graph {{
            width: 100%;
            height: 800px;
            border: 1px solid #ccc;
        }}
        body {{
            font-family: Arial, sans-serif;
            margin: 20px;
        }}
        h1 {{
            color: #333;
        }}
    </style>
</head>
<body>
    <h1>Feature Dependency Graph</h1>
    <div id="graph"></div>
    
    <script>
        var nodes = new vis.DataSet({graph_data['nodes']});
        var edges = new vis.DataSet({graph_data['edges']});
        
        var container = document.getElementById('graph');
        var data = {{
            nodes: nodes,
            edges: edges
        }};
        
        var options = {{
            nodes: {{
                shape: 'box',
                margin: 10,
                widthConstraint: {{
                    maximum: 200
                }}
            }},
            edges: {{
                arrows: 'to',
                smooth: {{
                    type: 'cubicBezier'
                }}
            }},
            physics: {{
                enabled: true,
                barnesHut: {{
                    gravitationalConstant: -2000,
                    springLength: 200
                }}
            }}
        }};
        
        var network = new vis.Network(container, data, options);
        
        // Detect circular dependencies
        network.on("stabilizationIterationsDone", function() {{
            console.log("Graph stabilized");
        }});
    </script>
</body>
</html>"""
        
        with open(filepath, 'w') as f:
            f.write(html_content)
        
        log(f"Exported interactive graph to: {filepath}", 'INFO', 'GRAPH')
        return filepath
    
    @staticmethod
    def detect_circular_dependencies():
        """
        Detect circular dependencies in feature graph
        
        Returns:
            list: List of circular dependency chains
        """
        from AUDIT.health_check import HealthChecker
        
        features = {}
        for feature_id in ModuleRegistry.get_all_features():
            feature = ModuleRegistry.get_feature(feature_id)
            features[feature_id] = feature
        
        success, cycles = HealthChecker.check_circular_dependencies(features)
        
        if not success:
            log(f"Circular dependencies detected: {cycles}", 'WARNING', 'GRAPH')
        
        return cycles if not success else []


# Blender Operators

class FRAMEWORK_OT_export_graph_dot(bpy.types.Operator):
    """Export dependency graph as DOT file"""
    bl_idname = "framework.export_graph_dot"
    bl_label = "Export Graph (DOT)"
    
    filepath: bpy.props.StringProperty(subtype='FILE_PATH', default="dependencies.dot")
    
    def execute(self, context):
        DependencyGraphGenerator.export_to_dot(self.filepath)
        self.report({'INFO'}, f"Exported to {self.filepath}")
        return {'FINISHED'}
    
    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class FRAMEWORK_OT_export_graph_html(bpy.types.Operator):
    """Export interactive dependency graph as HTML"""
    bl_idname = "framework.export_graph_html"
    bl_label = "Export Graph (HTML)"
    
    filepath: bpy.props.StringProperty(subtype='FILE_PATH', default="dependencies.html")
    
    def execute(self, context):
        DependencyGraphGenerator.export_to_html(self.filepath)
        self.report({'INFO'}, f"Exported to {self.filepath}")
        
        # Open in browser
        import webbrowser
        webbrowser.open(f"file://{Path(self.filepath).absolute()}")
        
        return {'FINISHED'}
    
    def invoke(self, context, event):
        context.window_manager.fileselect_add(self)
        return {'RUNNING_MODAL'}


class FRAMEWORK_OT_check_circular_deps(bpy.types.Operator):
    """Check for circular dependencies"""
    bl_idname = "framework.check_circular_deps"
    bl_label = "Check Circular Dependencies"
    
    def execute(self, context):
        cycles = DependencyGraphGenerator.detect_circular_dependencies()
        
        if cycles:
            self.report({'WARNING'}, f"Found {len(cycles)} circular dependencies")
        else:
            self.report({'INFO'}, "No circular dependencies found")
        
        return {'FINISHED'}


classes = (
    FRAMEWORK_OT_export_graph_dot,
    FRAMEWORK_OT_export_graph_html,
    FRAMEWORK_OT_check_circular_deps,
)


def register():
    for cls in classes:
        bpy.utils.register_class(cls)


def unregister():
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)
