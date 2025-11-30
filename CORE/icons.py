import bpy

class FrameworkIcons:
    """
    Centralized Icon Management
    - Ensures compatibility across Blender versions
    - Provides fallback icons if missing
    - Single source of truth for UI consistency
    """
    
    # Status Icons
    STATUS_ACTIVE = 'CHECKMARK'
    STATUS_WARNING = 'ERROR'
    STATUS_ERROR = 'CANCEL'
    STATUS_INFO = 'INFO'
    
    # Log Icons
    LOG_DEBUG = 'CONSOLE'
    LOG_INFO = 'INFO'
    LOG_WARNING = 'ERROR'
    LOG_ERROR = 'CANCEL'
    
    # Action Icons
    ACTION_TRASH = 'TRASH'
    ACTION_RELOAD = 'FILE_REFRESH'
    ACTION_SAVE = 'FILE_TICK'
    ACTION_ADD = 'ADD'
    ACTION_REMOVE = 'REMOVE'
    ACTION_PLAY = 'PLAY'
    ACTION_PAUSE = 'PAUSE'
    
    # Feature Icons
    FEATURE_DEFAULT = 'PLUGIN'
    FEATURE_UV = 'UV'
    FEATURE_MAT = 'MATERIAL'
    FEATURE_MESH = 'MESH_DATA'
    FEATURE_CURVE = 'CURVE_DATA'
    
    # UI/System Icons
    UI_PREFERENCES = 'PREFERENCES'
    UI_SETTINGS = 'SETTINGS'
    UI_MODIFIER = 'MODIFIER'
    UI_OUTLINER = 'OUTLINER'
    UI_PROPERTIES = 'PROPERTIES'
    UI_EXPERIMENTAL = 'EXPERIMENTAL'
    
    # Tree/Graph Icons
    GRAPH_NODETREE = 'NODETREE'
    GRAPH_NODE = 'NODE'
    
    # Selection/State Icons
    STATE_CHECKBOX = 'CHECKBOX_HLT'
    STATE_RADIO_ON = 'RADIOBUT_ON'
    STATE_RADIO_OFF = 'RADIOBUT_OFF'
    STATE_LOCKED = 'LOCKED'
    STATE_UNLOCKED = 'UNLOCKED'
    
    # File Icons
    FILE_TEXT = 'FILE_TEXT'
    FILE_FOLDER = 'FILE_FOLDER'
    FILE_REFRESH = 'FILE_REFRESH'
    FILE_TICK = 'FILE_TICK'
    
    # Time/Performance Icons
    TIME_CLOCK = 'TIME'
    TIME_SORTTIME = 'SORTTIME'
    TIME_RECOVER = 'RECOVER_LAST'
    
    # Network/Cloud Icons
    NET_INTERNET = 'INTERNET'
    NET_URL = 'URL'
    
    # Resource Icons
    RES_MEMORY = 'MEMORY'
    
    # Tool Icons
    TOOL_SETTINGS = 'TOOL_SETTINGS'
    TOOL_PRESET = 'PRESET'
    
    # World/Environment Icons
    WORLD = 'WORLD'
    LIGHT = 'LIGHT'
    
    # Question/Help Icons
    HELP_QUESTION = 'QUESTION'
    HELP_INFO = 'INFO'
    
    @classmethod
    def get(cls, name, fallback='QUESTION'):
        """Safely get icon, returning fallback if not found"""
        return getattr(cls, name, fallback)
    
    @classmethod
    def validate(cls, icon_name):
        """
        Validate if an icon name could be valid
        Returns: (bool, str) - (is_valid, message)
        """
        # Check if it's in our constants
        for attr in dir(cls):
            if not attr.startswith('_') and attr.isupper():
                if getattr(cls, attr) == icon_name:
                    return True, f"Icon '{icon_name}' is defined in Icons class"
        
        # If not in constants, it might still be a valid Blender icon
        # but we recommend using the Icons class
        return False, f"Icon '{icon_name}' not in Icons class. Consider adding it or use Icons constants."

# Global accessor
Icons = FrameworkIcons
