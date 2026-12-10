"""House grade for Mitchie lifestyle photos: soft S-curve, ivory highlights, navy shadows, light sharpening.
Never applied to before/after pairs, so the proof stays untouched."""
import sys
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
def grade(src, dst, strength=1.0):
    im = Image.open(src).convert("RGB")
    a = np.asarray(im).astype(np.float32) / 255
    # soft S-curve for depth
    s = 0.22 * strength
    a = a + s * (a - 0.5) * (1 - np.abs(2 * a - 1)) * 2 * 0.5
    a = np.clip(a, 0, 1)
    L = (0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2])[..., None]
    shadow = np.array([14, 27, 51]) / 255     # navy
    high = np.array([255, 250, 238]) / 255    # ivory
    ws = np.clip(1 - L * 2.2, 0, 1) * 0.22 * strength
    wh = np.clip((L - 0.55) * 2.2, 0, 1) * 0.9 * strength
    a = a * (1 - ws) + shadow * ws
    a = a * (1 - wh * (1 - high))  # pull blue out of the brightest areas, toward ivory
    a = np.clip(a, 0, 1)
    out = Image.fromarray((a * 255).astype(np.uint8))
    out = ImageEnhance.Color(out).enhance(1 - 0.08 * strength)
    out = out.filter(ImageFilter.UnsharpMask(radius=1.4, percent=int(70 * strength), threshold=2))
    out.save(dst, quality=88, optimize=True, progressive=True)
if __name__ == "__main__":
    grade(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
