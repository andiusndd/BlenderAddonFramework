# Creating End-User Products

This guide shows developers how to create distributable addons for end-users.

---

## Quick Start

### Method 1: Interactive Script (Recommended)

```bash
python create_addon.py
```

**Follow the prompts**:
```
Addon Name: My Pro Tools
Author Name: John Doe
Description: Professional modeling tools
Category: Mesh
Version: 1.0.0
```

**Output**:
- `../MyProTools/` - Source folder
- `../MyProTools_v1_0_0.zip` - Distribution package

---

### Method 2: Manual

1. **Copy framework**:
   ```bash
   cp -r BlenderAddonFramework MyAddon
   cd MyAddon
   ```

2. **Edit `__init__.py`**:
   ```python
   bl_info = {
       "name": "My Addon",
       "author": "Your Name",
       "version": (1, 0, 0),
       # ...
   }
   ```

3. **Remove developer files**:
   ```bash
   rm -rf CLI/ DOCS/ TESTS/ TUTORIAL.md build_release.py
   ```

4. **Remove example features**:
   ```bash
   rm -rf modules/example_*
   ```

5. **Add your features**:
   ```bash
   # Keep only your custom features in modules/
   ```

6. **Create zip**:
   ```bash
   cd ..
   zip -r MyAddon.zip MyAddon/
   ```

---

## What Gets Included

### ✅ Included in End-User Addon
- `__init__.py` - Entry point
- `CORE/` - Framework core
- `AUDIT/` - Logging system
- `SYSTEM/` - Services
- `FEATURE/` - Feature framework
- `modules/` - **Your features** (user-facing tools)
- `PRESETS/` - Preset storage
- `I18N/` - Translations
- `README.md` - End-user instructions

### ❌ Excluded (Developer-Only)
- `CLI/` - Scaffolding tools
- `DOCS/` - Developer documentation
- `TESTS/` - Unit tests
- `TUTORIAL.md` - Developer tutorial
- `build_release.py` - Build script
- `create_addon.py` - This script
- `CHANGELOG.md` - Developer changelog
- `modules/example_*` - Example features (optional)

---

## Customization Checklist

### 1. Metadata (`__init__.py`)
```python
bl_info = {
    "name": "My Addon",           # ← Change this
    "author": "Your Name",         # ← Change this
    "version": (1, 0, 0),         # ← Change this
    "blender": (3, 6, 0),         # Minimum Blender version
    "location": "View3D > Sidebar > MyAddon",  # ← Change this
    "description": "My custom tools",  # ← Change this
    "category": "3D View",        # ← Change this
}
```

### 2. Features (`modules/`)
- Remove `example_uv_tools/`
- Remove `example_materials/`
- Keep only **your** features

### 3. UI Category
Edit your feature panels:
```python
class MY_TOOL_PT_panel(bpy.types.Panel):
    bl_category = 'MyAddon'  # ← Change from 'Framework'
```

### 4. README.md
Create end-user README:
```markdown
# My Addon

## Installation
1. Download zip
2. Install in Blender
3. Enable addon

## Usage
- Feature 1: Does X
- Feature 2: Does Y
```

---

## Example: Creating "Mesh Pro Tools"

### Step 1: Run Script
```bash
python create_addon.py
```

**Input**:
```
Addon Name: Mesh Pro Tools
Author: Studio XYZ
Description: Professional mesh modeling toolkit
Category: Mesh
Version: 1.0.0
```

### Step 2: Verify Output
```
../MeshProTools/
├── __init__.py          (updated metadata)
├── CORE/
├── AUDIT/
├── SYSTEM/
├── FEATURE/
├── modules/
│   └── (your features only)
└── README.md           (end-user guide)

../MeshProTools_v1_0_0.zip  (ready to distribute!)
```

### Step 3: Test
1. Install `MeshProTools_v1_0_0.zip` in Blender
2. Enable "Mesh: Mesh Pro Tools"
3. Check sidebar → "Mesh" tab
4. Test all features

### Step 4: Distribute
- Upload to Gumroad
- Share on Blender Market
- Post on GitHub releases
- Send to clients

---

## Distribution Channels

### Free Distribution
- **GitHub Releases**: Free hosting
- **Gumroad**: Free + paid options
- **Itch.io**: Indie-friendly
- **BlenderArtists**: Community forum

### Commercial
- **Blender Market**: Official marketplace
- **Gumroad**: Direct sales
- **Your website**: Full control

---

## Versioning

Use semantic versioning: `MAJOR.MINOR.PATCH`

**Examples**:
- `1.0.0` - Initial release
- `1.1.0` - New features added
- `1.1.1` - Bug fixes
- `2.0.0` - Breaking changes

**Update in**:
- `__init__.py` → `bl_info["version"]`
- `README.md` → Version number
- Zip filename → `MyAddon_v2_0_0.zip`

---

## Support Strategy

### Option 1: GitHub Issues
- Free
- Public
- Community can help

### Option 2: Email Support
- Direct communication
- Private
- More work

### Option 3: Discord Server
- Real-time help
- Community building
- Requires moderation

---

## Licensing

Framework is **MIT licensed** - you can:
- ✅ Sell your addon commercially
- ✅ Keep source private
- ✅ Modify framework code
- ✅ No attribution required (but appreciated!)

**Recommendation**: Include license info in your addon:
```
Built with Blender Addon Framework (MIT License)
https://github.com/yourusername/BlenderAddonFramework
```

---

## Marketing Tips

### 1. Create Demo Video
- Show features in action
- 2-3 minutes max
- Upload to YouTube

### 2. Screenshots
- High quality
- Show UI clearly
- Before/after comparisons

### 3. Documentation
- Quick start guide
- Feature list with images
- FAQ section

### 4. Pricing (if commercial)
- Research competitors
- Consider $5-$50 range
- Offer updates for free

---

## Update Strategy

### For Users
1. Build new version: `python create_addon.py`
2. Increment version number
3. Create changelog
4. Upload new zip
5. Notify users

### Backwards Compatibility
Framework handles:
- Settings migration
- API versioning
- Preset compatibility

Users can upgrade without losing data!

---

## Troubleshooting

### "Addon won't install"
- Check zip structure (folder inside zip)
- Verify `__init__.py` exists
- Check Blender version compatibility

### "Features don't appear"
- Check `bl_category` in panels
- Verify features are in `modules/`
- Check Debug Panel for errors

### "Users report bugs"
- Ask for Debug Panel logs
- Check Blender console output
- Test on their Blender version

---

## Success Checklist

Before releasing:
- [ ] Tested in clean Blender install
- [ ] All features work
- [ ] No errors in console
- [ ] README is clear
- [ ] Version number updated
- [ ] Screenshots ready
- [ ] Demo video created (optional)
- [ ] Support channel ready
- [ ] Pricing decided (if commercial)
- [ ] License included

---

## Example Products

### Mesh Tools Pro
```
Addon Name: Mesh Tools Pro
Features:
- Advanced boolean operations
- Mesh cleanup tools
- UV unwrapping presets
Price: $15
```

### Animation Helper
```
Addon Name: Animation Helper
Features:
- Pose library manager
- Keyframe tools
- Timeline markers
Price: Free (donations)
```

### Render Optimizer
```
Addon Name: Render Optimizer
Features:
- Batch rendering
- Render presets
- Output management
Price: $25
```

---

## Next Steps

1. Run `python create_addon.py`
2. Customize your addon
3. Test thoroughly
4. Create marketing materials
5. Choose distribution channel
6. Launch!

**Good luck with your addon! 🚀**
