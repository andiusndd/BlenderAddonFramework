# Smart Bake Automation - Addon Specification

## Tổng quan

Addon tự động hóa quy trình bake texture trong Blender với preset system và one-click workflow.

## User Insights

- **Mục đích:** Game assets + Archviz (cả hai tùy project)
- **Workflow:** High-to-low poly + Procedural materials (cả hai)
- **Maps cần bake:** Tất cả (Diffuse, Normal, AO, Roughness, Metallic, Emission, Combined, Shadow, Position, UV, Environment, Glossy, Transmission)
- **Pain points:** Mark seam tối ưu và UV Maps trên atlas tối ưu

---

## Full Workflow (10 Steps)

### Step 1: Chuẩn bị Mesh
- Auto check & report mesh errors
- Auto fix common issues
- Remove doubles

### Step 2: Mark Seams
- Smart seam detection
- Based on sharp angles
- Based on material boundaries
- One-click mark all
- Preview before apply

### Step 3: UV Unwrap
- Auto select all
- Smart UV Project option
- Minimize stretching
- Show stretching preview

### Step 4: UV Packing
- Auto pack với margin
- Maximize coverage
- Show coverage percentage
- Auto rotate islands

### Step 5: Tạo Image Textures
- Auto create all needed images
- Based on preset (Game/Archviz)
- Auto naming convention
- Batch create all map types

### Step 6: Setup Material Nodes
- Auto add Image Texture nodes
- Auto link to correct image
- Auto select node before bake

### Step 7: Cấu hình Bake Settings
- Auto set bake type
- Auto set margin
- Preset configurations
- Remember last settings

### Step 8: Bake từng Map
- Queue all selected maps
- Auto switch bake type
- Auto select correct image node
- Progress bar
- One-click bake all

### Step 9: Save Images
- Auto save all images
- Organized folder structure
- Consistent naming
- Multi-format export option

### Step 10: High-poly to Low-poly (Optional)
- Auto detect high/low
- Auto cage generation
- Ray distance auto-calculate
- Preview cage

---

## Full Bake Settings

### General Settings
- Render Engine: Cycles/Eevee
- Device: CPU/GPU Compute
- Samples: 1-4096
- Adaptive Sampling: Enable/Disable
- Noise Threshold: 0.001-1.0

### Output Settings
- Resolution X/Y: 256-8192
- Square lock option
- Margin Type: Extend/Adjacent Faces
- Margin: 0-64 px

### Bake Types

#### Diffuse
- Contributions: Direct, Indirect, Color

#### Normal
- Space: Tangent/Object/World
- R/G/B: +X/-X/+Y/-Y/+Z/-Z

#### Ambient Occlusion
- Distance: 0.0-100.0
- Only Local: Yes/No
- Inside (Inverted): Yes/No

#### Roughness
- No additional settings

#### Metallic
- No additional settings

#### Emission
- No additional settings

#### Combined
- Lighting: Direct, Indirect
- Contributions: Diffuse, Glossy, Transmission, Emit

#### Shadow
- No additional settings

#### Position
- No additional settings

#### UV
- No additional settings

#### Environment
- No additional settings

#### Glossy
- Direct, Indirect

#### Transmission
- Direct, Indirect

### Selected to Active (High-to-Low)
- Use Cage: Yes/No
- Cage Object: Select
- Cage Extrusion: 0.0-1.0
- Max Ray Distance: 0.0 (infinite)

### UV Settings
- Mark Seams Angle Threshold: 0-180°
- Sharp Edges: Yes/No
- Material Boundaries: Yes/No
- Island Boundaries: Yes/No
- Unwrap Method: Angle Based/Conformal
- Fill Holes: Yes/No
- Correct Aspect: Yes/No
- Pack Islands Margin: 0.0-1.0
- Rotate: Yes/No
- Scale to Bounds: Yes/No

### Performance
- Tile Size: Auto/256/512/1024/2048
- Use Denoising: Yes/No
- Denoiser: OptiX/OpenImageDenoise

### Output Path
- Base Path: Custom
- Create Subfolder per Object: Yes/No
- Naming Pattern: {object}_{map}_{res}

---

## Image Formats Supported

| Format | Extension | Bit Depth | Alpha | Use Case |
|--------|-----------|-----------|-------|----------|
| PNG | .png | 8/16 | ✅ | Web, Game, General |
| JPEG | .jpg | 8 | ❌ | Web, Preview |
| TIFF | .tif | 8/16/32 | ✅ | Print, Archival |
| TARGA | .tga | 8 | ✅ | Game Engines |
| BMP | .bmp | 8 | ❌ | Windows |
| OpenEXR | .exr | 16/32 | ✅ | VFX, HDR |
| EXR Multilayer | .exr | 16/32 | ✅ | Compositing |
| HDR | .hdr | 32 | ❌ | Environment |
| DDS | .dds | 8 | ✅ | DirectX Games |
| WEBP | .webp | 8 | ✅ | Web Optimized |
| PSD | .psd | 8/16 | ✅ | Photoshop |

### Format-specific Settings
- Color Depth: 8/16/32-bit
- Compression: 0-100% (PNG/TIFF)
- Quality: 0-100% (JPEG/WEBP)
- Codec: ZIP/PIZ/RLE/DWAA (EXR)
- Save Alpha Channel: Yes/No

---

## Preset System

### Default Presets

| Preset | Resolution | Samples | Maps | Format |
|--------|------------|---------|------|--------|
| Game Mobile | 512 | 64 | Diffuse, Normal, AO | PNG 8-bit |
| Game Desktop | 2048 | 128 | Diffuse, Normal, AO, Roughness, Metallic | PNG 8-bit |
| Archviz | 4096 | 256 | All | PNG 16-bit |
| Film/VFX | 8192 | 512 | All | EXR 32-bit |
| Web/Preview | 1024 | 64 | Diffuse, Normal | WEBP |

### Preset Features
- Save current settings as preset
- Load preset
- Edit preset (full settings access)
- Delete preset
- Import/Export presets

---

## UI Layout

### Main Panel (Quick Bake)
```
┌─────────────────────────────────┐
│ SMART BAKE AUTOMATION      [?] │
├─────────────────────────────────┤
│ Preset: [Game Desktop 2K ▼]    │
│ [Edit Preset] [+ New] [🗑]      │
│                                 │
│ Preview: 2048x2048, PNG         │
│ Maps: Diffuse+Normal+AO+...     │
│                                 │
│ [══════ AUTO BAKE ALL ══════]  │
│                                 │
│ ☑ Auto Mark Seams              │
│ ☑ Auto UV Unwrap               │
│ ☑ Auto Pack Islands            │
│                                 │
│ Progress: Idle                  │
│ ░░░░░░░░░░░░░░░░░░░░░░░░ 0%    │
└─────────────────────────────────┘
```

### Preset Editor (Popup)
- Full access to all settings listed above
- Save/Save as New/Reset/Cancel buttons

---

## Output Structure

```
//textures/
└── {ObjectName}/
    ├── {ObjectName}_Diffuse_2048.png
    ├── {ObjectName}_Normal_2048.png
    ├── {ObjectName}_AO_2048.png
    ├── {ObjectName}_Roughness_2048.png
    ├── {ObjectName}_Metallic_2048.png
    └── ...
```

---

## Technical Notes

- Addon chạy native với Blender API
- Sử dụng Framework để development
- Export ra `.zip` standalone cho end-user
- Tương thích Blender 3.6+

---

## Status: SPECIFICATION COMPLETE

Chờ implementation sau khi Framework được bổ sung validation.
