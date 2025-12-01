---
description: Package and deploy addon for production
---

# Deploy Addon

Complete guide to packaging and deploying the Blender Addon Framework.

## Pre-Deployment Checklist

- [ ] All features working correctly
- [ ] All tests passing (`python run_tests.py`)
- [ ] Audit passes with no issues
- [ ] Version numbers updated
- [ ] CHANGELOG.md updated
- [ ] Documentation up to date

## Step 1: Update Version

Update `__init__.py`:

```python
bl_info = {
    "name": "Blender Addon Framework",
    "author": "Your Name",
    "version": (1, 2, 0),  # Update this
    "blender": (3, 6, 0),
    "location": "View3D > Sidebar > Framework",
    "description": "Your description",
    "category": "Development",
}
```

## Step 2: Update CHANGELOG

Add release notes to `CHANGELOG.md`:

```markdown
## [1.2.0] - 2024-01-15

### Added
- New feature X
- Support for Y

### Changed
- Improved Z performance

### Fixed
- Bug in A
- Issue with B
```

## Step 3: Run Quality Checks

```bash
# Run all tests
python run_tests.py

# Run audit (in Blender)
# Framework Debug panel → "Run Full Audit"
```

## Step 4: Build Release Package

### Option A: Using build_release.py

```bash
python build_release.py
```

Output: `dist/BlenderAddonFramework_v1.2.0.zip`

### Option B: Using create_addon.py

For customized end-user addon:

```bash
python create_addon.py
```

This creates a customized package with:
- Your addon name
- Selected features only
- Clean structure for end-users

### Option C: Manual Packaging

```bash
# Create dist directory
mkdir -p dist

# Create zip (exclude dev files)
zip -r dist/MyAddon_v1.2.0.zip . \
    -x "*.pyc" \
    -x "*__pycache__*" \
    -x ".git/*" \
    -x ".gitignore" \
    -x ".agent/*" \
    -x "TESTS/*" \
    -x "*.md" \
    -x "dist/*" \
    -x "*.ini" \
    -x "run_tests.py" \
    -x "requirements*.txt"
```

## Step 5: Test Installation

1. **Fresh Blender installation**:
   - Use portable Blender or clean profile
   - Edit → Preferences → Add-ons → Install
   - Select your .zip file
   - Enable the addon

2. **Verify**:
   - [ ] Addon enables without errors
   - [ ] All features appear in UI
   - [ ] Basic functionality works
   - [ ] No console errors

## Step 6: Create Release

### GitHub Release

```bash
# Tag the release
git tag -a v1.2.0 -m "Release v1.2.0"
git push origin v1.2.0

# Create release on GitHub
# - Go to Releases → New Release
# - Select tag v1.2.0
# - Add release notes from CHANGELOG
# - Attach .zip file
```

### Release Notes Template

```markdown
# Release v1.2.0

## Highlights
- Major new feature X
- Performance improvements

## What's New
- Feature A: Description
- Feature B: Description

## Bug Fixes
- Fixed issue with X
- Resolved Y problem

## Installation
1. Download `MyAddon_v1.2.0.zip`
2. In Blender: Edit → Preferences → Add-ons → Install
3. Select the downloaded zip file
4. Enable "My Addon"

## Requirements
- Blender 3.6 or newer

## Upgrade Notes
- If upgrading from v1.1.x, remove old version first
```

## Files to Include

### ✅ Include

```
├── __init__.py
├── CORE/
├── AUDIT/
├── SYSTEM/
├── FEATURE/
├── modules/
├── CLI/
├── I18N/
├── DOCS/
├── README.md
├── LICENSE
└── CHANGELOG.md
```

### ❌ Exclude

```
├── __pycache__/
├── *.pyc
├── .git/
├── .gitignore
├── .agent/
├── TESTS/
├── dist/
├── *.ini
├── run_tests.py
├── requirements*.txt
├── build_release.py
├── create_addon.py
```

## Distribution Channels

### Blender Market

1. Create seller account
2. Upload .zip file
3. Add screenshots and description
4. Set pricing
5. Submit for review

### Gumroad

1. Create product
2. Upload .zip file
3. Add description and images
4. Set pricing
5. Publish

### GitHub Releases

1. Free distribution
2. Version tracking
3. Issue tracking
4. Community contributions

### BlenderArtists Forum

1. Create thread in Released Scripts
2. Add description and screenshots
3. Link to download
4. Respond to feedback

## Post-Release

1. **Monitor feedback**:
   - GitHub Issues
   - BlenderArtists comments
   - Email support

2. **Track bugs**:
   - Create issues for reported bugs
   - Prioritize fixes

3. **Plan next release**:
   - Collect feature requests
   - Update roadmap

## Hotfix Process

For critical bugs:

```bash
# Create hotfix branch
git checkout -b hotfix/1.2.1

# Fix the bug
# ...

# Update version to 1.2.1
# Update CHANGELOG

# Merge and tag
git checkout main
git merge hotfix/1.2.1
git tag -a v1.2.1 -m "Hotfix v1.2.1"
git push origin main --tags

# Build and release
python build_release.py
```

## Automation (CI/CD)

`.github/workflows/release.yml`:

```yaml
name: Release

on:
  push:
    tags:
      - 'v*'

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: pip install -r requirements-dev.txt
      
      - name: Run tests
        run: python run_tests.py
      
      - name: Build release
        run: python build_release.py
      
      - name: Create Release
        uses: softprops/action-gh-release@v1
        with:
          files: dist/*.zip
          body_path: CHANGELOG.md
```

## Version Numbering

Follow Semantic Versioning (SemVer):

- **MAJOR** (1.x.x): Breaking changes
- **MINOR** (x.1.x): New features, backward compatible
- **PATCH** (x.x.1): Bug fixes, backward compatible

Examples:
- `1.0.0` → `1.0.1`: Bug fix
- `1.0.1` → `1.1.0`: New feature
- `1.1.0` → `2.0.0`: Breaking change
