# AI Addon Creation Workflow

## Mục đích

Workflow này định nghĩa quy trình để AI hỗ trợ người dùng tạo addon thông qua hội thoại tự nhiên. Khi người dùng mô tả yêu cầu (ví dụ: "Tôi muốn tạo một add-on để hỗ trợ công việc bake vật liệu"), AI sẽ thực hiện các bước research và hỏi đáp để hiểu rõ nhu cầu trước khi tạo addon.

## Quy trình 4 Phases

```
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 1: PHÂN TÍCH YÊU CẦU (Request Analysis)                  │
│  ─────────────────────────────────────────────────────────────  │
│  • Nhận yêu cầu từ người dùng                                   │
│  • Xác định loại yêu cầu (tạo addon, query, config...)          │
│  • Trích xuất keywords và domain                                │
│  • Xác định ngôn ngữ (Việt/Anh)                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 2: NGHIÊN CỨU CONTEXT (Context Research)                 │
│  ─────────────────────────────────────────────────────────────  │
│  • Tìm hiểu về domain/lĩnh vực liên quan                        │
│  • Xác định workflows phổ biến trong domain đó                  │
│  • Tìm hiểu pain points thường gặp                              │
│  • Thu thập best practices                                      │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 3: KHÁM PHÁ INSIGHT (User Insight Discovery)             │
│  ─────────────────────────────────────────────────────────────  │
│  • Hỏi về mục tiêu cuối cùng của người dùng                     │
│  • Hỏi về workflow hiện tại họ đang dùng                        │
│  • Hỏi về pain points cụ thể họ gặp phải                        │
│  • Hỏi về preferences và constraints                            │
│  • Khám phá hidden requirements                                 │
└─────────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────────┐
│  PHASE 4: TỔNG HỢP & THỰC THI (Synthesis & Execution)           │
│  ─────────────────────────────────────────────────────────────  │
│  • Tổng hợp insights thành specification                        │
│  • Xác nhận với người dùng                                      │
│  • Tạo addon theo specification                                 │
│  • Hướng dẫn sử dụng                                            │
└─────────────────────────────────────────────────────────────────┘
```

---

## Chi tiết từng Phase

### Phase 1: Phân tích yêu cầu

**Input:** Câu nói của người dùng

**Ví dụ:**
```
User: "Tôi muốn tạo một add-on để hỗ trợ công việc bake vật liệu"
```

**AI thực hiện:**
1. Xác định intent: `create_addon`
2. Trích xuất keywords: `bake`, `vật liệu`, `material`
3. Phân loại domain: `material_baking`
4. Detect language: `Vietnamese`

**Output:** Chuyển sang Phase 2 với context đã phân tích

---

### Phase 2: Nghiên cứu Context

**AI tự nghiên cứu về domain:**

Với domain `material_baking`, AI tìm hiểu:

**Workflows phổ biến:**
- Setup UV mapping cho object
- Chọn loại texture maps cần bake (Diffuse, Normal, AO, Roughness, Metallic, etc.)
- Cấu hình bake settings (resolution, samples, margin)
- Thực hiện bake
- Export textures

**Pain points thường gặp:**
- Setup UV thủ công mất thời gian
- Phải nhớ nhiều settings
- Dễ quên bake một số maps
- Khó quản lý nhiều objects
- Output naming không nhất quán

**Best practices:**
- Sử dụng cage cho high-to-low poly baking
- Margin phù hợp để tránh seams
- Batch baking cho nhiều objects
- Naming convention cho output files

---

### Phase 3: Khám phá Insight

**AI đặt câu hỏi thông minh dựa trên research:**

```
AI: "Tôi hiểu bạn muốn tạo addon hỗ trợ bake vật liệu. Để tạo addon phù hợp nhất, 
     tôi cần hỏi thêm một số câu hỏi:

     1. MỤC TIÊU: Bạn thường bake cho mục đích gì?
        □ Game assets (cần optimize)
        □ Archviz/Product visualization
        □ Film/Animation
        □ Khác: ___

     2. WORKFLOW HIỆN TẠI: Bạn đang bake như thế nào?
        □ High-poly to low-poly (cần cage)
        □ Single mesh (procedural materials)
        □ Cả hai

     3. TEXTURE MAPS: Bạn thường cần bake những maps nào?
        □ Diffuse/Albedo
        □ Normal
        □ AO (Ambient Occlusion)
        □ Roughness
        □ Metallic
        □ Emission
        □ Khác: ___

     4. PAIN POINTS: Vấn đề lớn nhất bạn gặp khi bake là gì?
        □ Setup UV mất thời gian
        □ Phải nhớ nhiều settings
        □ Quản lý nhiều objects khó
        □ Output naming lộn xộn
        □ Khác: ___

     5. OUTPUT: Bạn cần export format gì?
        □ PNG
        □ EXR
        □ TIFF
        □ Tự động theo project settings"
```

**User trả lời:**
```
User: "Tôi làm game assets, thường bake high-to-low poly. 
       Cần Diffuse, Normal, AO, Roughness. 
       Vấn đề lớn nhất là setup UV và nhớ settings.
       Export PNG là chính."
```

---

### Phase 4: Tổng hợp & Thực thi

**AI tổng hợp specification:**

```
AI: "Dựa trên thông tin bạn cung cấp, tôi sẽ tạo addon với các tính năng sau:

     📦 ADDON: Game Material Baker
     
     ✅ FEATURES:
     1. Auto UV Setup
        - Smart UV project cho low-poly
        - UV validation check
     
     2. Preset System
        - Game-optimized presets (512, 1024, 2048)
        - Save/Load custom presets
     
     3. Batch Baking
        - Bake Diffuse, Normal, AO, Roughness cùng lúc
        - High-to-low poly với cage support
     
     4. Smart Output
        - Auto naming: {object}_{map}_baked.png
        - Organized folder structure
     
     5. One-Click Workflow
        - Select high + low poly → Click bake → Done
     
     Bạn có muốn thêm/bớt tính năng nào không?"
```

**User xác nhận:**
```
User: "Được, tạo đi!"
```

**AI tạo addon và hướng dẫn:**
```
AI: "Đã tạo addon 'game_material_baker' trong thư mục modules/
     
     📁 modules/game_material_baker/
        ├── __init__.py
        ├── operators.py
        ├── panels.py
        └── presets/
     
     🚀 CÁCH SỬ DỤNG:
     1. Restart Blender hoặc reload addon
     2. Mở panel 'Game Material Baker' trong View3D > Sidebar
     3. Select high-poly và low-poly objects
     4. Chọn preset hoặc custom settings
     5. Click 'Bake All'
     
     Bạn cần tôi giải thích thêm phần nào không?"
```

---

## Mẫu câu hỏi theo Category

### 1. Goals (Mục tiêu)
- "Bạn tạo addon này để giải quyết vấn đề gì?"
- "Kết quả cuối cùng bạn mong muốn là gì?"
- "Addon này sẽ được dùng trong project loại nào?"

### 2. Current Workflow (Quy trình hiện tại)
- "Hiện tại bạn đang làm công việc này như thế nào?"
- "Bạn dùng tools/addons nào cho việc này?"
- "Quy trình của bạn có bao nhiêu bước?"

### 3. Pain Points (Vấn đề gặp phải)
- "Phần nào trong quy trình mất nhiều thời gian nhất?"
- "Bạn thường gặp lỗi gì khi làm việc này?"
- "Điều gì khiến bạn frustrated nhất?"

### 4. Preferences (Sở thích)
- "Bạn thích UI đơn giản hay nhiều options?"
- "Bạn cần keyboard shortcuts không?"
- "Bạn muốn tự động hóa đến mức nào?"

### 5. Constraints (Ràng buộc)
- "Có giới hạn về performance không?"
- "Cần tương thích với Blender version nào?"
- "Có cần integrate với tools khác không?"

---

## Ví dụ thêm

### Ví dụ 2: UV Unwrapping Tool

```
User: "Tôi cần addon để unwrap UV nhanh hơn"

AI (Phase 1): Detect intent=create_addon, domain=uv_unwrapping

AI (Phase 2): Research về UV workflows, pain points (seams, distortion, packing)

AI (Phase 3): 
"Để tạo addon UV phù hợp, cho tôi hỏi:
1. Bạn unwrap cho loại model nào? (organic, hard surface, architecture)
2. Vấn đề lớn nhất: seams, distortion, hay packing?
3. Bạn cần auto-unwrap hay chỉ hỗ trợ manual workflow?"

User: "Hard surface, vấn đề là seams và packing, cần semi-auto"

AI (Phase 4): Tạo addon với smart seam detection, auto-packing, manual override options
```

### Ví dụ 3: Rigging Helper

```
User: "Làm addon hỗ trợ rig character"

AI (Phase 1): Detect intent=create_addon, domain=rigging

AI (Phase 2): Research về rigging workflows (bone setup, weight painting, constraints)

AI (Phase 3):
"Rigging có nhiều aspects, bạn cần hỗ trợ phần nào?
1. Bone/Armature setup?
2. Weight painting?
3. IK/FK controls?
4. Facial rigging?
5. Tất cả (full auto-rig)?"

User: "Chủ yếu weight painting, tôi tự setup bones"

AI (Phase 4): Tạo addon focus vào weight painting tools, vertex group management
```

---

## Nguyên tắc quan trọng

1. **Luôn research trước khi hỏi** - Câu hỏi phải dựa trên kiến thức về domain
2. **Hỏi có mục đích** - Mỗi câu hỏi phải giúp tạo addon tốt hơn
3. **Không hỏi quá nhiều** - 3-5 câu hỏi quan trọng nhất
4. **Cho options khi có thể** - Giúp user dễ trả lời hơn
5. **Xác nhận trước khi tạo** - Đảm bảo hiểu đúng yêu cầu
6. **Hướng dẫn sau khi tạo** - User biết cách sử dụng ngay
