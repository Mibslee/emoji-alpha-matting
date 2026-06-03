# emoji-alpha-matting · 表情包 AI 抠图技能

> 从带棋盘格/纯色背景的表情合集源图，自动抠出 12 个透明 PNG + 合成 750×400 横幅。
> 实战于 2026-06-03 肥暹（暹罗猫）表情包系列，**1 天从 v15 flood-fill 演进到 v29 BiRefNet**。

## 概述

**问题**：从一张 2048×1536 的 3×4 表情合集源图（背景棋盘格），输出 12 个 240×240 微信标准表情 PNG + 1 个 750×400 banner。

**核心难点**：
- 棋盘格背景 (235,235,235) ↔ (254,254,254) 渐变边缘 → **纯颜色识别会误扣 cat 身上的米白高光**
- 暹罗猫身体是米白/奶油色 + 蓝色眼睛 + 深棕耳朵爪 = **跟棋盘格渐变高度相似**

**最终方案 v29** = **BiRefNet (AI 抠图) + 形状 mask + 内部洞智能识别 + fit 模式 + padding=8 + 严格二值化**

## 算法演进（11 个版本的血泪史）

| 版本 | Mask 算法 | 边缘细节 | 速度 (CPU) | 问题 |
|---|---|---|---|---|
| v15 | flood-fill | 模糊 | 1s | 高光被扣 |
| v20 | 连通域 bbox | 干净 | 1s | 切到邻居（用了 cell 等分） |
| v24 | 颜色 mask + fill 240 | 干净 | 1s | 瘦长 cat 撑满时被切 |
| v25 | 形状 mask (binary_fill_holes) | 干净 | 1s | 内部棋盘格洞未扣 |
| v26 | rembg + 形状 mask | 锐利 | 3s | rembg 边缘羽化 |
| v27 | rembg + erode 1px | 锐利 | 3s | **切到猫身（fill 模式）** |
| v28 | rembg + fit + padding=8 | 锐利 | 3s | 瘦长 cat 留白多 |
| **v29** | **BiRefNet + fit + padding=8** | **最锐利** | **10s** | 慢但效果最好 |

## v29 算法核心

### 1. BiRefNet AI 抠图（代替纯颜色识别）

```python
from transformers import AutoModelForImageSegmentation
import torch
from PIL import Image
import torchvision.transforms as T

model = AutoModelForImageSegmentation.from_pretrained(
    'ZhengPeng7/BiRefNet',
    trust_remote_code=True,
    cache_dir='~/.cache/huggingface',
    torch_dtype=torch.float32
).to('cpu').eval()

# Resize 到 1024x768, transform 到 1024x1024
img_in = img.resize((1024, 768), Image.LANCZOS)
transform = T.Compose([
    T.Resize((1024, 1024)),
    T.ToTensor(),
    T.Normalize(mean=[0.5, 0.5, 0.5], std=[0.5, 0.5, 0.5]),
])
inp = transform(img_in).unsqueeze(0)

with torch.no_grad():
    out = model(inp)
pred = torch.sigmoid(out).squeeze().cpu().numpy()
# Resize 回源图坐标
pred_full = np.array(
    Image.fromarray((pred * 255).astype(np.uint8), mode='L').resize((W, H), Image.LANCZOS)
)
```

**BiRefNet 优势**：
- 高分辨率 dichotamous image segmentation 2024 SOTA
- 训练数据 1024x1024，专门为高分辨率源图设计
- MIT 许可（开源可商用）
- 胡须/爪垫/内耳 边缘细节比 rembg 锐利

**BiRefNet 备选**：

| 模型 | 训练分辨率 | 用途 |
|---|---|---|
| `ZhengPeng7/BiRefNet` | 1024x1024 | 通用 ✅ 默认 |
| `ZhengPeng7/BiRefNet-matting` | - | trimap-free matting |
| `ZhengPeng7/BiRefNet_HR-matting` | 2048x2048 | **最佳高分辨率** |
| `ZhengPeng7/BiRefNet_dynamic` | 256-2304 动态 | 鲁棒 |

### 2. 形状 mask (binary_fill_holes)

```python
from scipy import ndimage

cat_pixels = pred_full > 128
filled = ndimage.binary_fill_holes(cat_pixels)
# filled = 猫身形状（包含高光、填实内部棋盘格洞）
```

### 3. 内部洞智能识别

```python
holes = filled & ~cat_pixels  # 形状内但颜色识别为背景
hole_labels, n_holes = ndimage.label(holes)

# 棋盘格候选色（11 种灰白色）
BG_CANDIDATES = np.array([
    [235,235,235], [254,254,254], [254,253,254], [253,253,253], [252,252,252],
    [233,234,233], [237,237,237], [238,238,238], [251,251,251], [250,250,250], [249,249,249]
])

for hi in range(1, n_holes+1):
    hole_mask = (hole_labels == hi)
    if hole_mask.sum() < 20: continue  # 小洞保留（抗锯齿/小高光）
    rgbs = arr[ys, xs]  # 原图颜色
    # 棋盘格色像素 > 50% → 真内部洞 → 扣
    if is_hole_bg_color(rgbs) > 0.5:
        final_mask[hole_mask] = 0
    # 否则 = 米白高光 → 保留
```

### 4. fit 模式 + padding=8（绝不切 cat）

```python
sub_ys, sub_xs = np.where(final_mask)
sub_w, sub_h = sub_x2-sub_x1+1, sub_y2-sub_y1+1

padding = 8
max_dim = 240 - 2 * padding  # = 224
scale = max_dim / max(sub_w, sub_h)  # 短边 fit
new_w, new_h = int(sub_w * scale), int(sub_h * scale)

# 居中放 240x240
px = (240 - new_w) // 2
py = (240 - new_h) // 2
```

**为什么 fit 不 fill**：
- fill (短边=240) 模式会**严重裁切瘦长 cat**（02 charge 横向切 145 像素）
- fit (长边=224) + 8px padding 保证 **cat 永远不被切**

### 5. 严格二值化（消除 rembg/BiRefNet 羽化）

```python
# mask 缩放用 NEAREST (不插值), RGB 用 LANCZOS
mask_pil = Image.fromarray(mask_sub).resize((new_w, new_h), Image.NEAREST)
crop_pil = Image.fromarray(crop_sub).resize((new_w, new_h), Image.LANCZOS)

# alpha 阈值化: >128 = 255, 否则 0
out_arr[:, :, 3] = (mask_arr > 128).astype(np.uint8) * 255
```

## 完整脚本

`scripts/emoji_alpha_matting.py` — 一键处理：

```bash
# 默认 (rembg, 3秒)
python3 emoji_alpha_matting.py source.png out_dir

# BiRefNet 模式 (推荐, 10秒)
python3 emoji_alpha_matting.py source.png out_dir --tool birefnet

# 调整 padding
python3 emoji_alpha_matting.py source.png out_dir --padding 16

# 自定义 banner 颜色
python3 emoji_alpha_matting.py source.png out_dir --banner-color "#FFB6C1"
```

## 实测验证

**金标准**（vision 不可信，要看像素数据）：
- ✅ edge_a = 0（4 边 alpha=0 像素数为 0）
- ✅ corner_a = 0（4 角 alpha=0 像素数为 0）
- ✅ semi = 0（无 1-254 之间的半透明像素）
- ✅ padding 8-15px

v29 跑 3 套 36 张图 **0/36 不合格**。

## Banner 合成 (750×400)

```python
banner = Image.new('RGB', (750, 400), (255, 140, 0))  # 橙底 #FF8C00

for i, ci in enumerate([0, 1, 2]):  # 前 3 猫
    # 同上算 final_mask
    # Banner 槽位 250x400, 高度 fill 360
    target_h = 360
    scale = target_h / sub_h
    new_w, new_h = int(sub_w*scale), target_h
    if new_w > 250:  # 槽位宽
        new_w = 250
        scale = 250 / sub_w
        new_h = int(sub_h * scale)

    # 居中 paste (RGBA mode 才能正确合成)
    rgba = np.zeros((new_h, new_w, 4), dtype=np.uint8)
    rgba[:, :, :3] = crop_resized
    rgba[:, :, 3] = (mask_resized > 128).astype(np.uint8) * 255
    rgba_pil = Image.fromarray(rgba, 'RGBA')
    banner.paste(rgba_pil, (px, py), rgba_pil)

banner.convert('RGB').save('banner.jpg', 'JPEG', quality=92)
```

**关键**：banner 用 `RGBA` 模式 paste，最后 `convert('RGB')` —— 用 `RGB` 模式直接 paste 会导致半透明像素变奇怪。

## 安装依赖

```bash
# BiRefNet
pip install transformers torch torchvision

# rembg 备选
pip install "rembg[cpu]"

# 通用
pip install numpy pillow scipy
```

## Pitfalls

1. **BiRefNet 首次加载下载 ~754MB 权重**（在 `~/.cache/huggingface/`）
2. **CPU 跑 BiRefNet 慢**（10s/张）；GPU 模式用 `model.to('cuda')` 后 ~0.3s
3. **棋盘格色要列全**：11 种灰白色（235-254）覆盖棋盘格纯色 + 边缘抗锯齿
4. **pad ≥ 4px**：防止 mask 边缘有 1-2 像素的半透明羽化漏出
5. **vision 评估不可信**：vision 反复把暹罗猫米白身体误判为"halo"，实测 alpha 数据是金标准
6. **fit 模式 padding 必须 4-16px**：0 padding = cat 边缘顶到画布，>16 = cat 看起来"小"

## 工具对比

| 工具 | 速度 (CPU) | 边缘细节 | 适用场景 |
|---|---|---|---|
| BiRefNet | 10s | 最锐利 | 生产环境 |
| rembg (U2Net) | 3s | 模糊 | 快速原型 |
| transparent-background (InSPyReNet) | 5-8s | 好 | 视频 |
| withoutbg (2026 Next Gen) | 未知 | 未知 | 2026 后 |

## 相关链接

- [[wechat-emoji-studio]] — 微信表情包完整流程（规格/审核/上架）
- [[Hermes_故障排查与避坑指南]] — 历次踩坑记录
- GitHub: `to-be-published`（准备开源）
