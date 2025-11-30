---
description: Fix icon errors in modules
---

# Fix Icon Errors

Follow these steps to fix icon-related errors in modules.

## Quick Fix for Hardcoded Icons

1. Open the file with hardcoded icons (usually `panels.py` or `operators.py`)

2. Add Icons import at the top:
   ```python
   from CORE.icons import Icons
   ```

3. Replace all hardcoded icon strings with Icons constants:
   - `icon='PREFERENCES'` → `icon=Icons.UI_PREFERENCES`
   - `icon='UV'` → `icon=Icons.FEATURE_UV`
   - `icon='PLAY'` → `icon=Icons.ACTION_PLAY`
   - `icon='SETTINGS'` → `icon=Icons.UI_SETTINGS`

4. See `CORE/icons.py` for complete list of available icons

## Common Icon Mappings

```python
# UI Icons
'PREFERENCES' → Icons.UI_PREFERENCES
'SETTINGS' → Icons.UI_SETTINGS
'MODIFIER' → Icons.UI_MODIFIER
'EXPERIMENTAL' → Icons.UI_EXPERIMENTAL

# Feature Icons
'PLUGIN' → Icons.FEATURE_DEFAULT
'UV' → Icons.FEATURE_UV
'MATERIAL' → Icons.FEATURE_MAT

# Actions
'PLAY' → Icons.ACTION_PLAY
'TRASH' → Icons.ACTION_TRASH
'FILE_TICK' → Icons.ACTION_SAVE

# Status
'INFO' → Icons.STATUS_INFO
'ERROR' → Icons.STATUS_ERROR
'CANCEL' → Icons.STATUS_ERROR
```

## Verify Fix

Run audit to ensure no hardcoded icons remain:
1. Open Blender
2. Framework Debug panel → "Run Full Audit"
3. Check for "Hardcoded icon" warnings
4. Should report 0 icon issues

## If Icon Not in Icons Class

Add it to `CORE/icons.py`:
```python
# Add to appropriate category
MY_ICON_NAME = 'BLENDER_ICON_NAME'
```
