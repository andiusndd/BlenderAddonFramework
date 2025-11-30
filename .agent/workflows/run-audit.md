---
description: Run system audit and health check
---

# Run System Audit

Comprehensive health check for the Blender Addon Framework.

## Method 1: From Blender UI

1. Open Blender with the addon installed

2. Open sidebar (N key) → Framework tab

3. Scroll to "Framework Debug" panel

4. Click "Run Full Audit" button

5. Check results:
   - Success: "Audit Passed: System Healthy"
   - Issues: "Audit Failed: N issues found. Check logs."

6. Review logs in the Debug Panel for details

## Method 2: Programmatic

From Blender's Python console:

```python
from FEATURE.module_registry import ModuleRegistry
from AUDIT.feature_auditor import FeatureAuditor

features = ModuleRegistry.get_all_features()
features_map = {fid: ModuleRegistry.get_feature(fid) for fid in features}

is_healthy, issues = FeatureAuditor.audit_loaded_features(features_map)

if is_healthy:
    print("✅ System Healthy")
else:
    print(f"❌ {len(issues)} issues:")
    for issue in issues:
        print(f"  - {issue}")
```

## What Gets Checked

The audit system checks:

1. **Dependencies**: All required dependencies exist
2. **Circular Dependencies**: No circular dependency chains
3. **Code Quality**:
   - Large files (>100KB)
   - TODO comments
   - Print statements (should use log)
   - Hardcoded icon strings (should use Icons class)
4. **File Encoding**: All files are readable

## Common Issues and Fixes

**"Missing dependency"**
- Add required feature to `DEPENDENCIES` list
- Ensure dependency feature is installed

**"Circular dependency detected"**
- Refactor to remove circular imports
- Use lazy imports
- Use ModuleRegistry.get_feature() instead of direct import

**"Hardcoded icon"**
- Replace `icon='STRING'` with `icon=Icons.CONSTANT`
- See fix-icons.md workflow

**"print() used"**
- Replace `print()` with `log()` from `AUDIT.logger`

**"TODO found"**
- Complete the TODO item
- Or remove if no longer needed
