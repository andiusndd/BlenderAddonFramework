import bpy
import queue
import time
from AUDIT.logger import log

class AsyncTaskManager:
    """
    Async Task Execution
    - Uses Blender's modal timer operator pattern
    - Prevents UI freezing for long tasks
    """
    _task_queue = queue.Queue()
    _is_running = False
    
    @classmethod
    def add_task(cls, task_func, args=(), kwargs=None, callback=None):
        """Add a task to the queue"""
        if kwargs is None: kwargs = {}
        cls._task_queue.put((task_func, args, kwargs, callback))
        log("Task added to queue", 'DEBUG', 'ASYNC')
        
        if not cls._is_running:
            cls._start_processor()

    @classmethod
    def _start_processor(cls):
        """Start the modal operator to process tasks"""
        if cls._is_running: return
        
        # Register and call the hidden operator
        bpy.ops.framework.async_processor('INVOKE_DEFAULT')
        cls._is_running = True

class FRAMEWORK_OT_async_processor(bpy.types.Operator):
    """Hidden operator to process async tasks"""
    bl_idname = "framework.async_processor"
    bl_label = "Async Processor"
    bl_options = {'INTERNAL'}
    
    _timer = None
    
    def modal(self, context, event):
        if event.type == 'TIMER':
            if AsyncTaskManager._task_queue.empty():
                AsyncTaskManager._is_running = False
                return self.cancel(context)
            
            # Process one task
            try:
                task_func, args, kwargs, callback = AsyncTaskManager._task_queue.get_nowait()
                result = task_func(*args, **kwargs)
                if callback:
                    callback(result)
            except Exception as e:
                log(f"Async task failed: {e}", 'ERROR', 'ASYNC')
                
        return {'PASS_THROUGH'}

    def execute(self, context):
        return self.invoke(context, None)

    def invoke(self, context, event):
        self._timer = context.window_manager.event_timer_add(0.1, window=context.window)
        context.window_manager.modal_handler_add(self)
        return {'RUNNING_MODAL'}

    def cancel(self, context):
        context.window_manager.event_timer_remove(self._timer)
        return {'FINISHED'}

def register():
    bpy.utils.register_class(FRAMEWORK_OT_async_processor)

def unregister():
    bpy.utils.unregister_class(FRAMEWORK_OT_async_processor)
