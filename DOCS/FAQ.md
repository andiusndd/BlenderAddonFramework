# Frequently Asked Questions (FAQ)

Common questions about the Blender Addon Framework.

---

## Installation

**Q: How do I install?**
A: Download zip → Blender → Edit → Preferences → Add-ons → Install → Enable

**Q: Addon won't enable?**
A: Check Blender version (3.6+), console for errors, debug panel

---

## Development

**Q: How to create a feature?**
A: `python CLI/addon_cli.py create-feature my_feature`

**Q: Do I modify framework code?**
A: No! Only modify `modules/` folder

**Q: How do features communicate?**
A: Via ModuleRegistry or EventBus

---

## Features

**Q: What are Base vs Advanced services?**
A: Base = essential (Presets, Flags), Advanced = optional (Events, Async)

**Q: How do presets work?**
A: `PresetManager.save_preset()` / `load_preset()` - stored as JSON

**Q: Can I disable a feature?**
A: Yes, use Feature Flags

---

## Troubleshooting

**Q: "NameError: name 'bpy' is not defined"**
A: Add `import bpy` at top of file

**Q: "Circular import detected"**
A: Use lazy imports inside functions

**Q: "Feature not found"**
A: Check folder structure, FEATURE_ID, restart Blender

---

## Performance

**Q: Will this slow Blender?**
A: No, ~60ms overhead total

**Q: How to optimize?**
A: Use Profiler, async tasks, resource cleanup

---

## Support

- GitHub Issues: Bug reports
- GitHub Discussions: Questions
- Discord: Community chat

See full docs in `DOCS/` folder!
