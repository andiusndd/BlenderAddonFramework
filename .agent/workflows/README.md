---
description: Overview of all available workflows
---

# Framework Workflows

Quick reference for all available workflows in the Blender Addon Framework v1.1.

## 📁 Available Workflows

### Feature Development
| Workflow | Description |
|----------|-------------|
| [create-feature.md](create-feature.md) | Create a new feature module with operators and panels |
| [add-service.md](add-service.md) | Add a new system service to SYSTEM layer |

### Quality & Testing
| Workflow | Description |
|----------|-------------|
| [run-audit.md](run-audit.md) | Run system health check and code audit |
| [run-tests.md](run-tests.md) | Run unit tests and property-based tests |
| [fix-icons.md](fix-icons.md) | Fix hardcoded icon errors |

### Debugging & Deployment
| Workflow | Description |
|----------|-------------|
| [debug.md](debug.md) | Debug common framework issues |
| [deploy.md](deploy.md) | Package and deploy addon for production |

## 🚀 Quick Start Commands

```bash
# Create new feature
cd CLI
python addon_cli.py create-feature my_tool --title "My Tool"

# Run tests (outside Blender)
python run_tests.py

# Build release package
python build_release.py

# Create end-user addon
python create_addon.py
```

## 🏗️ Framework Structure

```
BlenderAddonFramework/
├── CORE/           # Layer 1: Core (addon_manager, icons, UI)
├── AUDIT/          # Layer 2: Logging, debugging, health checks
├── SYSTEM/         # Layer 3: Services (events, async, presets)
│   ├── base_services/
│   ├── advanced_services/
│   └── v2_services/
├── FEATURE/        # Layer 4: Feature management
│   ├── feature_base.py
│   ├── module_registry.py
│   └── auto_discovery.py
├── modules/        # Layer 5: Your features (USER CODE)
│   ├── example_counter/
│   └── example_listener/
├── CLI/            # Developer tools
├── TESTS/          # Unit & property tests
├── DOCS/           # Documentation
└── .agent/workflows/
```

## 📚 Learning Path

1. **New to framework?**
   - Read `DOCS/ARCHITECTURE.md`
   - Study `modules/example_counter/` and `modules/example_listener/`
   - Follow `create-feature.md` workflow

2. **Building features?**
   - Use `create-feature.md` to scaffold
   - Reference `DOCS/API_REFERENCE.md`
   - Run `run-audit.md` before committing

3. **Deploying?**
   - Run `run-tests.md` to verify
   - Follow `deploy.md` workflow

## ✅ Best Practices

- Use `Icons` class from `CORE.icons` for all icons
- Use `log()` from `AUDIT.logger` instead of `print()`
- Declare dependencies in `DEPENDENCIES` list
- Use `EventBus` for loose coupling between features
- Use `call_feature()` for inter-feature communication
- Run audit before every commit
- Write tests for your features

## 🔗 Quick References

- [Architecture Guide](../DOCS/ARCHITECTURE.md)
- [API Reference](../DOCS/API_REFERENCE.md)
- [Feature Development](../DOCS/FEATURE_DEVELOPMENT.md)
- [FAQ](../DOCS/FAQ.md)
