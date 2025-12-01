# Hướng dẫn tương tác với AI để tạo Addon

## Giới thiệu

Bạn có thể yêu cầu AI tạo addon bằng cách mô tả nhu cầu của mình bằng ngôn ngữ tự nhiên. AI sẽ hỏi thêm một số câu hỏi để hiểu rõ yêu cầu trước khi tạo addon phù hợp.

## Cách sử dụng

### Bước 1: Mô tả yêu cầu

Bắt đầu bằng cách mô tả addon bạn muốn tạo:

```
"Tôi muốn tạo một add-on để hỗ trợ công việc bake vật liệu"
```

hoặc

```
"I need an addon to help with UV unwrapping"
```

### Bước 2: Trả lời câu hỏi của AI

AI sẽ hỏi một số câu hỏi để hiểu rõ hơn:

```
AI: "Để tạo addon phù hợp, cho tôi hỏi:
     1. Bạn thường bake cho mục đích gì? (game, archviz, film)
     2. Bạn cần bake những loại map nào?
     3. Vấn đề lớn nhất bạn gặp khi bake là gì?"
```

Trả lời càng chi tiết, addon càng phù hợp với nhu cầu của bạn.

### Bước 3: Xác nhận specification

AI sẽ tổng hợp và trình bày specification:

```
AI: "Dựa trên thông tin bạn cung cấp, addon sẽ có:
     - Feature A: ...
     - Feature B: ...
     - Feature C: ...
     
     Bạn có muốn thêm/bớt gì không?"
```

Xác nhận hoặc yêu cầu điều chỉnh.

### Bước 4: Nhận addon và hướng dẫn

AI sẽ tạo addon và hướng dẫn cách sử dụng.

---

## Ví dụ chi tiết

### Ví dụ 1: Material Baking Addon

**Bạn:**
```
Tôi muốn tạo addon hỗ trợ bake vật liệu cho game
```

**AI:**
```
Tôi hiểu bạn cần addon bake vật liệu cho game. Để tạo addon phù hợp:

1. Bạn thường bake theo cách nào?
   □ High-poly to low-poly (cần cage)
   □ Single mesh với procedural materials
   □ Cả hai

2. Bạn cần bake những maps nào?
   □ Diffuse  □ Normal  □ AO  □ Roughness  □ Metallic

3. Vấn đề lớn nhất khi bake?
   □ Setup mất thời gian
   □ Nhớ settings khó
   □ Quản lý nhiều objects
```

**Bạn:**
```
High-to-low poly, cần Diffuse, Normal, AO, Roughness. 
Vấn đề là setup và nhớ settings.
```

**AI:**
```
Tôi sẽ tạo addon "Game Material Baker" với:

✅ Auto UV Setup - Smart UV cho low-poly
✅ Preset System - Game-optimized presets
✅ Batch Baking - Bake nhiều maps cùng lúc
✅ Smart Output - Auto naming và folder organization

Bạn đồng ý không?
```

**Bạn:**
```
OK, tạo đi
```

**AI tạo addon và hướng dẫn sử dụng.**

---

### Ví dụ 2: Rigging Helper

**Bạn:**
```
Cần addon hỗ trợ rig character
```

**AI:**
```
Rigging có nhiều phần, bạn cần hỗ trợ phần nào?

1. Bone/Armature setup?
2. Weight painting?
3. IK/FK controls?
4. Facial rigging?
```

**Bạn:**
```
Chủ yếu weight painting
```

**AI:**
```
Addon "Weight Paint Helper" sẽ có:

✅ Smart Weight Transfer - Copy weights giữa meshes
✅ Symmetry Tools - Mirror weights dễ dàng
✅ Vertex Group Manager - Quản lý groups nhanh
✅ Smooth/Normalize - Fix weight issues

Tạo nhé?
```

---

## Tips để có addon tốt hơn

### ✅ Nên làm

- **Mô tả mục đích cụ thể**: "bake cho game assets" thay vì chỉ "bake"
- **Nói về workflow hiện tại**: AI hiểu context sẽ tạo addon phù hợp hơn
- **Chia sẻ pain points**: Addon sẽ giải quyết đúng vấn đề bạn gặp
- **Trả lời chi tiết**: Càng nhiều thông tin, addon càng tốt

### ❌ Không nên

- **Yêu cầu quá chung chung**: "Tạo addon hay hay" - AI không biết bạn cần gì
- **Bỏ qua câu hỏi**: Thiếu thông tin = addon không phù hợp
- **Yêu cầu quá phức tạp một lúc**: Nên chia nhỏ thành nhiều addons

---

## Các loại yêu cầu được hỗ trợ

| Loại yêu cầu | Ví dụ |
|--------------|-------|
| Tạo addon mới | "Tạo addon để..." |
| Liệt kê features | "Có những features nào?" |
| Thông tin feature | "Feature X làm gì?" |
| Bật/tắt feature | "Bật feature X" |
| Hỏi về workflow | "Làm sao để bake vật liệu?" |

---

## Ngôn ngữ hỗ trợ

- 🇻🇳 Tiếng Việt
- 🇬🇧 English

AI sẽ tự động detect và trả lời bằng ngôn ngữ bạn sử dụng.
