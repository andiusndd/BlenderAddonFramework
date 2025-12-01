---
description: Fix hardcoded icon errors in modules
---

# Fix Icon Errors

Guide to fixing icon-related errors in the framework.

## Quick Fix

1. Add import at top of file:
   ```python
   from CORE.icons import Icons
   ```

2. Replace hardcoded strings with Icons constants:
   ```python
   # Before
   layout.label(icon='PREFERENCES')
   
   # After
   layout.label(icon=Icons.UI_PREFERENCES)
   ```

## Complete Icon Mapping

### Status Icons

| Hardcoded | Icons Constant | Usage |
|-----------|----------------|-------|
| `'CHECKMARK'` | `Icons.STATUS_ACTIVE` | Success, enabled |
| `'ERROR'` | `Icons.STATUS_WARNING` | Warning |
| `'CANCEL'` | `Icons.STATUS_ERROR` | Error, failed |
| `'INFO'` | `Icons.STATUS_INFO` | Information |

### Log Icons

| Hardcoded | Icons Constant | Usage |
|-----------|----------------|-------|
| `'CONSOLE'` | `Icons.LOG_DEBUG` | Debug messages |
| `'INFO'` | `Icons.LOG_INFO` | Info messages |
| `'ERROR'` | `Icons.LOG_WARNING` | Warning messages |
| `'CANCEL'` | `Icons.LOG_ERROR` | Error messages |

### Action Icons

| Hardcoded | Icons Constant | Usage |
|-----------|----------------|-------|
| `'TRASH'` | `Icons.ACTION_TRASH` | Delete |
| `'FILE_REFRESH'` | `Icons.ACTION_RELOAD` | Reload, refresh |
| `'FILE_TICK'` | `Icons.ACTION_SAVE` | Save |
| `'PLAY'` | `Icons.ACTION_PLAY` | Play, execute |

### Feature Icons

| Hardcoded | Icons Constant | Usage |
|-----------|----------------|-------|
| `'PLUGIN'` | `Icons.FEATURE_DEFAULT` | Default feature |
| `'UV'` | `Icons.FEATURE_UV` | UV tools |
| `'MATERIAL'` | `Icons.FEATURE_MAT` | Material tools |

### UI Icons

| Hardcoded | Icons Constant | Usage |
|-----------|----------------|-------|
| `'PREFERENCES'` | `Icons.UI_PREFERENCES` | Settings, preferences |
| `'SETTINGS'` | `Icons.UI_SETTINGS` | Settings |
| `'MODIFIER'` | `Icons.UI_MODIFIER` | Modifiers |
| `'EXPERIMENTAL'` | `Icons.UI_EXPERIMENTAL` | Experimental features |

## Adding New Icons

If you need an icon not in the Icons class:

1. Open `CORE/icons.py`
2. Add to appropriate category:

```python
class FrameworkIcons:
    # ... existing icons ...
    
    # Add your icon
    MY_NEW_ICON = 'BLENDER_ICON_NAME'
```

3. Use in your code:
```python
from CORE.icons import Icons
layout.label(icon=Icons.MY_NEW_ICON)
```

## Finding Blender Icon Names

In Blender:
1. Edit → Preferences → Interface
2. Enable "Developer Extras"
3. Hover over any icon to see its name

Or use the Icon Viewer addon:
1. Edit → Preferences → Add-ons
2. Search "Icon Viewer"
3. Enable it
4. View → Icon Viewer

## Automated Fix Script

Create `scripts/fix_icons.py`:

```python
#!/usr/bin/env python
"""Automatically fix hardcoded icons."""

import re
from pathlib import Path

ICON_MAP = {
    "'PREFERENCES'": "Icons.UI_PREFERENCES",
    "'SETTINGS'": "Icons.UI_SETTINGS",
    "'CHECKMARK'": "Icons.STATUS_ACTIVE",
    "'ERROR'": "Icons.STATUS_WARNING",
    "'CANCEL'": "Icons.STATUS_ERROR",
    "'INFO'": "Icons.STATUS_INFO",
    "'TRASH'": "Icons.ACTION_TRASH",
    "'FILE_REFRESH'": "Icons.ACTION_RELOAD",
    "'FILE_TICK'": "Icons.ACTION_SAVE",
    "'PLAY'": "Icons.ACTION_PLAY",
    "'PLUGIN'": "Icons.FEATURE_DEFAULT",
    "'UV'": "Icons.FEATURE_UV",
    "'MATERIAL'": "Icons.FEATURE_MAT",
    "'CONSOLE'": "Icons.LOG_DEBUG",
}

def fix_file(filepath: Path) -> int:
    """Fix icons in a single file. Returns number of fixes."""
    content = filepath.read_text()
    original = content
    fixes = 0
    
    for old, new in ICON_MAP.items():
        pattern = rf"icon={old}"
        if re.search(pattern, content):
            content = re.sub(pattern, f"icon={new}", content)
            fixes += 1
    
    if fixes > 0:
        # Add import if not present
        if "from CORE.icons import Icons" not in content:
            # Add after other imports
            import_line = "from CORE.icons import Icons\n"
            if "import bpy" in content:
                content = content.replace("import bpy\n", f"import bpy\n{import_line}")
            else:
                content = import_line + content
        
        filepath.write_text(content)
        print(f"Fixed {fixes} icons in {filepath}")
    
    return fixes

def main():
    modules_path = Path("modules")
    total_fixes = 0
    
    for py_file in modules_path.rglob("*.py"):
        total_fixes += fix_file(py_file)
    
    print(f"\nTotal fixes: {total_fixes}")

if __name__ == "__main__":
    main()
```

Run:
```bash
python scripts/fix_icons.py
```

## Verification

After fixing, run audit:

```bash
# In Blender
# Framework Debug panel → "Run Full Audit"

# Or run tests
python run_tests.py
```

Should report 0 icon issues.

## Best Practices

1. **Always use Icons class**: Never hardcode icon strings
2. **Import at top**: Add import at file top, not in functions
3. **Use semantic names**: `Icons.STATUS_ERROR` not `Icons.CANCEL`
4. **Check Icons class first**: Before adding new icons
5. **Run audit**: After any icon changes

## Troubleshooting

### "Icons not defined"

**Cause**: Missing import.

**Fix**:
```python
from CORE.icons import Icons
```

### "AttributeError: Icons has no attribute X"

**Cause**: Icon constant doesn't exist.

**Fix**: Add to `CORE/icons.py` or use existing constant.

### Icon doesn't display

**Cause**: Invalid Blender icon name.

**Fix**: Verify icon name exists in Blender's icon set.
