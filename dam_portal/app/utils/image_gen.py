"""
Generate placeholder images for DAM portal prototype.
Each image has a gradient-like background with category/product info overlaid.
"""

import base64
import random
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont

# Category → (base color, accent color)
CATEGORY_COLORS = {
    "リビング":     ((232, 190, 140), (180, 130,  80)),
    "ダイニング":   ((210, 145,  95), (160,  95,  55)),
    "寝室":         ((140, 170, 210), ( 90, 120, 170)),
    "オフィス":     ((160, 175, 185), (100, 115, 130)),
    "キッチン":     ((190, 215, 195), (130, 165, 140)),
    "エントランス": (( 80, 100, 120), ( 50,  70,  90)),
    "子供部屋":     ((245, 190, 210), (210, 140, 170)),
}

# Furniture item names per category
ITEMS = {
    "リビング":     ["ソファ", "センターテーブル", "フロアランプ", "テレビボード", "ラグ"],
    "ダイニング":   ["ダイニングテーブル", "チェア", "食器棚", "ベンチ", "照明"],
    "寝室":         ["ベッドフレーム", "ナイトテーブル", "チェスト", "ウォードローブ", "デスク"],
    "オフィス":     ["デスク", "チェア", "シェルフ", "パーテーション", "ローカビネット"],
    "キッチン":     ["カウンター", "スツール", "収納ラック", "ダイニングセット", "バーワゴン"],
    "エントランス": ["シューズボックス", "ミラー", "コートハンガー", "ベンチ", "サイドボード"],
    "子供部屋":     ["学習デスク", "チェア", "棚", "ベッド", "おもちゃ収納"],
}


def _make_gradient(w: int, h: int, c1: tuple, c2: tuple) -> Image.Image:
    """Simple left→right gradient."""
    img = Image.new("RGB", (w, h))
    for x in range(w):
        r = int(c1[0] + (c2[0] - c1[0]) * x / w)
        g = int(c1[1] + (c2[1] - c1[1]) * x / w)
        b = int(c1[2] + (c2[2] - c1[2]) * x / w)
        for y in range(h):
            img.putpixel((x, y), (r, g, b))
    return img


def generate_image_b64(category: str, item: str, asset_id: str,
                       width: int = 320, height: int = 240) -> str:
    """Return a base64-encoded PNG placeholder image."""
    c1, c2 = CATEGORY_COLORS.get(category, ((180, 180, 180), (120, 120, 120)))
    img = _make_gradient(width, height, c1, c2)
    draw = ImageDraw.Draw(img)

    # Semi-transparent overlay rectangle at bottom
    overlay = Image.new("RGBA", (width, 60), (0, 0, 0, 120))
    img.paste(overlay, (0, height - 60), overlay)

    draw = ImageDraw.Draw(img)

    # Category text (top-left)
    draw.rectangle([(8, 8), (len(category) * 11 + 16, 28)], fill=(255, 255, 255, 180))
    draw.text((12, 10), category, fill=(50, 50, 50))

    # Asset ID (top-right)
    draw.text((width - 65, 10), asset_id, fill=(255, 255, 255))

    # Item name (bottom overlay)
    draw.text((10, height - 50), item, fill=(255, 255, 255))

    # Simulated furniture icon (simple shapes)
    cx, cy = width // 2, height // 2
    # Base shape representing furniture
    draw.rectangle([cx - 40, cy - 20, cx + 40, cy + 20], outline=(255, 255, 255, 200), width=2)
    draw.line([cx - 35, cy + 20, cx - 35, cy + 35], fill=(255, 255, 255), width=2)
    draw.line([cx + 35, cy + 20, cx + 35, cy + 35], fill=(255, 255, 255), width=2)

    buf = BytesIO()
    img.save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


def get_image_b64(asset: dict) -> str:
    """Generate or retrieve (cached in asset) the b64 image for an asset."""
    if "_b64" not in asset:
        asset["_b64"] = generate_image_b64(
            asset["category"], asset["item"],
            asset["id"], asset["img_width"], asset["img_height"]
        )
    return asset["_b64"]
