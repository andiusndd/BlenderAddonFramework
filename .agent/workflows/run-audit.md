---
description: Run system health check and code audit
---

# Run System Audit

Comprehensive health check for the Blender Addon Framework.

## Method 1: From Blender UI

1. Open Blender with addon installed
2. Open sidebar (N key) → Framework tab
3. Scroll to "Framework Debug" panel
4. Click "Run Full Audit" button
5. Check results:
   - ✅ "Audit Passed: System Healthy"
   - ❌ "Audit Failed: N issues found. Check logs."
6. Review logs in Debug Panel for details

## Method 2: From Blender Console

```python
from FEATURE.module_registry import ModuleRegistry
from AUDIT.feature_auditor import FeatureAuditor
from AUDIT.health_check import HealthChecker

# Get all features
features = ModuleRegistry.get_all_features()
features_map = {f.FEATURE_ID: f for f in features}

# Run feature audit
is_healthy, issues = FeatureAuditor.audit_loaded_features(features_map)

if is_healthy:
    print("✅ Feature Audit Passed")
else:
    print(f"❌ {len(issues)} issues found:")
    for issue in issues:
        print(f"  - {issue}")

# Check dependencies
dep_ok, dep_issues = HealthChecker.check_dependencies(features_map)
if not dep_ok:
    print("❌ Dependency issues:")
    for issue in dep_issues:
        print(f"  - {issue}")

# Check circular dependencies
circ_ok, cycles = HealthChecker.check_circular_dependencies(features_map)
if not circ_ok:
    print("❌ Circular dependencies:")
    for cycle in cycles:
        print(f"  - {' -> '.join(cycle)}")
```

## Method 3: Run Tests (Outside Blender)

```bash
# Run all tests including property-based tests
python run_tests.py

# Run with verbose output
python run_tests.py -v
```

## What Gets Checked

### Feature Audit

| Check | Description |
|-------|-------------|
| Required attributes | `FEATURE_ID`, `FEATURE_NAME` exist |
| Lifecycle hooks | `on_register`, `on_unregister` implemented |
| API exposure | `get_api()` returns valid dict |

### Dependency Check

| Check | Description |
|-------|-------------|
| Missing dependencies | All declared dependencies exist |
| Circular dependencies | No A → B → A chains |
| Load order | Dependencies load before dependents |

### Code Quality

| Check | Description |
|-------|-------------|
| Hardcoded icons | Should use `Icons` class |
| Print statements | Should use `log()` |
| Large files | Files > 100KB flagged |
| TODO comments | Unfinished work flagged |
| File encoding | All files readable |

## Common Issues and Fixes

### "Missing dependency: X"

**Cause**: Feature declares dependency that doesn't exist.

**Fix**:
```python
# Check DEPENDENCIES list
DEPENDENCIES = ["existing_feature"]  # Must exist in modules/
```

### "Circular dependency detected: A → B → A"

**Cause**: Features depend on each other.

**Fix**:
1. Refactor to remove circular dependency
2. Use EventBus for loose coupling instead of direct dependency
3. Extract shared code to a service

```python
# Instead of direct dependency
# feature_a depends on feature_b
# feature_b depends on feature_a

# Use EventBus
EventBus.publish("data_ready", data={"value": x})
EventBus.subscribe("data_ready", self._on_data_ready)
```

### "Hardcoded icon: 'ICON_NAME'"

**Cause**: Using string literals for icons.

**Fix**:
```python
# Before
layout.label(icon='PREFERENCES')

# After
from CORE.icons import Icons
layout.label(icon=Icons.UI_PREFERENCES)
```

See [fix-icons.md](fix-icons.md) for complete mapping.

### "print() statement found"

**Cause**: Using print() instead of framework logging.

**Fix**:
```python
# Before
print("Debug info")

# After
from AUDIT.logger import log
log("Debug info", 'DEBUG', 'MY_FEATURE')
```

### "TODO found in code"

**Cause**: Unfinished work in codebase.

**Fix**:
1. Complete the TODO item
2. Remove if no longer needed
3. Convert to GitHub issue if tracking elsewhere

## Audit Script

Create `scripts/audit.py` for CI/CD:

```python
#!/usr/bin/env python
"""Run audit outside Blender."""

import sys
from pathlib import Path
from unittest.mock import MagicMock

# Mock bpy
sys.modules['bpy'] = MagicMock()

# Add project to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from FEATURE.auto_discovery import FeatureDiscovery
from FEATURE.module_registry import ModuleRegistry
from AUDIT.feature_auditor import FeatureAuditor

def main():
    # Discover features
    modules_path = Path(__file__).parent.parent / "modules"
    FeatureDiscovery.discover_and_register(modules_path)
    
    # Get features
    features = ModuleRegistry.get_all_features()
    features_map = {f.FEATURE_ID: f for f in features}
    
    # Run audit
    is_healthy, issues = FeatureAuditor.audit_loaded_features(features_map)
    
    if is_healthy:
        print("✅ Audit Passed")
        return 0
    else:
        print(f"❌ Audit Failed: {len(issues)} issues")
        for issue in issues:
            print(f"  - {issue}")
        return 1

if __name__ == "__main__":
    sys.exit(main())
```

## Pre-Commit Hook

Add to `.git/hooks/pre-commit`:

```bash
#!/bin/bash
echo "Running audit..."
python scripts/audit.py
if [ $? -ne 0 ]; then
    echo "Audit failed. Fix issues before committing."
    exit 1
fi

echo "Running tests..."
python run_tests.py -q
if [ $? -ne 0 ]; then
    echo "Tests failed. Fix issues before committing."
    exit 1
fi

echo "All checks passed!"
```

## Verification Checklist

Before committing:

- [ ] Audit passes with no issues
- [ ] All tests pass
- [ ] No hardcoded icons
- [ ] No print statements
- [ ] No circular dependencies
- [ ] All dependencies exist
- [ ] No TODO items (or tracked in issues)
