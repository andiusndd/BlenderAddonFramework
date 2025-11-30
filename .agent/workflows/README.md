---
description: Overview of all available workflows
---

# Framework Workflows

Quick reference for all available workflows in the Blender Addon Framework.

## Feature Development

- **create-feature.md** - Create a new feature module
- **add-service.md** - Add a new system service
- **debug.md** - Debug common framework issues

## Quality & Testing

- **run-audit.md** - Run system health check and audit
- **fix-icons.md** - Fix icon-related errors
- **run-tests.md** - Run unit tests (if available)

## Deployment

- **deploy.md** - Package and deploy addon for production

## How to Use Workflows

Each workflow file contains:
- Description of the task
- Step-by-step instructions
- Code examples
- Best practices
- Common issues and solutions

## Quick Commands

```bash
# Create new feature
python CLI/addon_cli.py generate my_feature --title "My Feature"

# Run from Blender console
from FEATURE.module_registry import ModuleRegistry
from AUDIT.feature_auditor import FeatureAuditor
features = ModuleRegistry.get_all_features()
features_map = {fid: ModuleRegistry.get_feature(fid) for fid in features}
is_healthy, issues = FeatureAuditor.audit_loaded_features(features_map)
```

## Framework Structure

```
BlenderAddonFramework/
├── CORE/           - Core functionality (icons, UI)
├── AUDIT/          - Logging, debugging, health checks
├── SYSTEM/         - Services (presets, events, async)
├── FEATURE/        - Feature management
├── modules/        - Feature modules
├── CLI/            - Command-line tools
├── DOCS/           - Documentation
└── .agent/
    └── workflows/  - These workflow files
```

## Getting Started

New to the framework?

1. Read DOCS/ARCHITECTURE.md
2. Read DOCS/FEATURE_DEVELOPMENT.md
3. Follow create-feature.md workflow
4. Run run-audit.md to verify

## Best Practices

- Always use Icons class for icons
- Use log() instead of print()
- Run audit before committing
- Follow naming conventions
- Write tests for features
- Document your code
