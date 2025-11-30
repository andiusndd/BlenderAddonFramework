---
description: Deploy addon for production
---

# Deploy Addon

Package and deploy the Blender Addon Framework for distribution.

## Prerequisites

1. Ensure all features are working
2. Run full audit and fix all issues
3. Update version numbers
4. Update CHANGELOG.md

## Steps

1. Update version in `__init__.py`:
   ```python
   bl_info = {
       "version": (1, 1, 0),  # Update this
       # ...
   }
   ```

2. Update CHANGELOG.md with release notes

3. Run full audit:
   ```bash
   # See run-audit.md workflow
   ```

4. Create distribution package:
   ```bash
   # Package entire addon folder
   # Exclude: __pycache__, .git, .agent, *.pyc
   ```

5. Test installation:
   - Install in clean Blender installation
   - Verify all features load
   - Test basic functionality

6. Create release:
   - Tag version in git
   - Create GitHub release
   - Attach .zip file

## Files to Include

✅ Include:
- All Python files (.py)
- README.md
- CHANGELOG.md
- DOCS/
- modules/
- CORE/, AUDIT/, SYSTEM/, FEATURE/
- CLI/
- I18N/

❌ Exclude:
- __pycache__/
- *.pyc
- .git/
- .gitignore
- .agent/ (optional)
- tests/ (optional, but recommended to include)

## Testing Checklist

Before releasing:

- [ ] Fresh Blender install test
- [ ] All example features work
- [ ] No console errors
- [ ] Audit passes
- [ ] Documentation up to date
- [ ] Version numbers updated
- [ ] CHANGELOG updated

## Distribution

Upload to:
- GitHub Releases
- Blender Market (if applicable)
- Gumroad (if applicable)
- BlenderArtists forum
