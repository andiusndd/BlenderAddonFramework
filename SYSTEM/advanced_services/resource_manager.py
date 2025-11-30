import bpy
import gc
from AUDIT.logger import log

class ResourceManager:
    """
    Resource Management System
    - Cleanup unused data blocks (meshes, materials, etc.)
    - Monitor memory usage
    """
    
    @staticmethod
    def cleanup_unused_data(data_type='ALL'):
        """
        Remove unused data blocks (0 users)
        """
        log(f"Cleaning up unused {data_type}...", 'INFO', 'RESOURCE')
        
        count = 0
        
        # Helper to clean generic collection
        def clean_collection(collection):
            removed = 0
            for item in collection:
                if item.users == 0:
                    collection.remove(item)
                    removed += 1
            return removed

        if data_type in ['ALL', 'MESH']:
            count += clean_collection(bpy.data.meshes)
        if data_type in ['ALL', 'MATERIAL']:
            count += clean_collection(bpy.data.materials)
        if data_type in ['ALL', 'TEXTURE']:
            count += clean_collection(bpy.data.textures)
        if data_type in ['ALL', 'IMAGE']:
            count += clean_collection(bpy.data.images)
            
        log(f"Removed {count} unused data blocks", 'INFO', 'RESOURCE')
        return count

    @staticmethod
    def force_garbage_collection():
        """Force Python GC"""
        gc.collect()
        log("Forced garbage collection", 'DEBUG', 'RESOURCE')
