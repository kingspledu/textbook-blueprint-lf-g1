"""PHASE 1: Measure exact pixel geometry, grayscale design tokens, and OCR blocks on pilot pages."""
import json
from pathlib import Path
import cv2
import numpy as np

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")
IMG_DIR = ROOT / "assets" / "original_pages"

W_PX, H_PX = 2360, 3245
W_PT, H_PT = 566.4, 778.8
PX_TO_PT = W_PT / W_PX  # 0.24 pt/px (exact at 300 dpi: 72/300 = 0.24)


def hex_from_rgb(bgr: np.ndarray) -> str:
    b, g, r = [int(round(x)) for x in bgr]
    return f"#{r:02X}{g:02X}{b:02X}"


def measure_chrome(img_path: Path) -> dict:
    img = cv2.imdecode(np.fromfile(str(img_path), dtype=np.uint8), cv2.IMREAD_COLOR)
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # 1. Top-right unit tab (gray filled area in top-right quadrant y: 0..320, x: 1700..2260)
    tab_roi = gray[20:260, 1750:2250]
    tab_mask = (tab_roi > 150) & (tab_roi < 230)
    ys, xs = np.where(tab_mask)
    tab_bbox = None
    tab_color = None
    if len(xs) > 500:
        x1, x2 = int(xs.min()) + 1750, int(xs.max()) + 1750
        y1, y2 = int(ys.min()) + 20, int(ys.max()) + 20
        tab_bbox = {"x": x1, "y": y1, "width": x2 - x1, "height": y2 - y1}
        tab_pixels = img[y1:y2, x1:x2][tab_mask[y1 - 20 : y2 - 20, x1 - 1750 : x2 - 1750]]
        tab_color = hex_from_rgb(np.median(tab_pixels, axis=0))

    # 2. Concept box (large rounded rectangle in y: 200..900)
    edges = cv2.Canny(gray[200:950, 20:2280], 40, 120)
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    concept_bbox = None
    for c in sorted(contours, key=cv2.contourArea, reverse=True):
        x, y, w, h = cv2.boundingRect(c)
        if w > 1800 and h > 250:
            concept_bbox = {"x": x + 20, "y": y + 200, "width": w, "height": h}
            break

    # 3. Footer pill bar (y: 3050..3230)
    footer_roi = gray[3060:3220, 10:2350]
    footer_mask = (footer_roi > 155) & (footer_roi < 230)
    fys, fxs = np.where(footer_mask)
    footer_bbox = None
    footer_color = None
    if len(fxs) > 1000:
        fx1, fx2 = int(fxs.min()) + 10, int(fxs.max()) + 10
        fy1, fy2 = int(fys.min()) + 3060, int(fys.max()) + 3060
        footer_bbox = {"x": fx1, "y": fy1, "width": fx2 - fx1, "height": fy2 - fy1}
        fpix = img[fy1:fy2, fx1:fx2][footer_mask[fy1 - 3060 : fy2 - 3060, fx1 - 10 : fx2 - 10]]
        footer_color = hex_from_rgb(np.median(fpix, axis=0))

    # 4. Primary text ink color (darkest 5% pixels inside main content area)
    content_roi = gray[300:2900, 100:2200]
    dark_mask = content_roi < 120
    text_color = None
    if dark_mask.sum() > 100:
        dark_vals = img[300:2900, 100:2200][dark_mask]
        text_color = hex_from_rgb(np.percentile(dark_vals, 20, axis=0))

    # 5. Background color (brightest median)
    bg_color = hex_from_rgb(np.percentile(img[300:2900, 100:2200].reshape(-1, 3), 90, axis=0))

    return {
        "file": img_path.name,
        "tab_bbox_px": tab_bbox,
        "tab_color": tab_color,
        "concept_bbox_px": concept_bbox,
        "footer_pill_bbox_px": footer_bbox,
        "footer_color": footer_color,
        "text_primary_color": text_color,
        "background_color": bg_color,
    }


def main() -> None:
    sample_pages = [11, 16, 38, 80, 92, 102]
    results = [measure_chrome(IMG_DIR / f"pdf_{p:03d}.jpeg") for p in sample_pages]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
