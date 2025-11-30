---
description: Create a new feature module
---

# Create New Feature Module

Follow these steps to create a new feature module for the Blender Addon Framework.

## Steps

1. Navigate to CLI directory
   ```bash
   cd CLI
   ```

2. Run the feature generator
   ```bash
   python addon_cli.py generate <feature_id> --title "<Feature Title>"
   ```
   Replace `<feature_id>` with lowercase_with_underscores format
   Replace `<Feature Title>` with the human-readable name

3. Verify the generated files in `modules/<feature_id>/`:
   - `__init__.py` - Feature class
   - `operators.py` - Operators
   - `panels.py` - UI panels

4. Customize the feature:
   - Edit `operators.py` to add your operators
   - Edit `panels.py` to design your UI
   - Use `Icons` class from `CORE.icons` for all icons
   - Use `log()` from `AUDIT.logger` for logging

5. Test in Blender:
   - Restart Blender
   - Open sidebar (N key)
   - Navigate to Framework tab
   - Verify your feature appears

6. Run audit to check for issues:
   - Open Framework Debug panel
   - Click "Run Full Audit"
   - Fix any reported issues

## Example

```bash
cd CLI
python addon_cli.py generate advanced_tools --title "Advanced Tools"
```

This creates `modules/advanced_tools/` with all necessary files.

## Best Practices

- Always use `Icons.CONSTANT` instead of `icon='STRING'`
- Use `log()` instead of `print()`
- Follow naming conventions: `FEATURE_ID_OT_operator_name`
- Add tests in `modules/<feature_id>/tests/`
