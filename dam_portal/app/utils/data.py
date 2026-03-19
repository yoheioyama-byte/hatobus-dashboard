"""
Sample data generator for DAM portal prototype.
Generates 50 furniture/interior image assets with realistic metadata.
"""

import random
from datetime import datetime, timedelta
from utils.image_gen import ITEMS, generate_image_b64

random.seed(42)

CATEGORIES = list(ITEMS.keys())

TAGS_BY_CATEGORY = {
    "リビング":     ["ナチュラル", "ウッド調", "植物", "広々", "間接照明", "ソファ", "ホワイト系"],
    "ダイニング":   ["ナチュラル", "ウッド調", "ファミリー向け", "コンパクト", "スタイリッシュ"],
    "寝室":         ["落ち着き", "高級感", "シンプル", "収納重視", "ホワイト系", "グレー系"],
    "オフィス":     ["機能的", "スタイリッシュ", "グレー系", "ダーク系", "効率重視"],
    "キッチン":     ["清潔感", "収納重視", "コンパクト", "ホワイト系", "モダン"],
    "エントランス": ["高級感", "スタイリッシュ", "ダーク系", "コンパクト", "スッキリ"],
    "子供部屋":     ["カラフル", "安全設計", "コンパクト", "収納重視", "ポップ"],
}

COMMON_TAGS = ["モダン", "シンプル", "人気", "新作", "定番"]

UPLOADERS = ["田中 健", "佐藤 美咲", "鈴木 拓也", "山田 花子", "中村 誠"]

SYNONYMS = {
    "ソファ": ["カウチ", "ソファー"],
    "ウッド調": ["木目", "木調", "ウッド"],
    "ホワイト系": ["白系", "白基調", "ホワイト"],
    "グレー系": ["グレー", "灰色系"],
    "ダーク系": ["ダーク", "濃色", "暗色系"],
    "ナチュラル": ["自然素材", "ナチュラル系"],
    "コンパクト": ["省スペース", "小型", "コンパクトサイズ"],
    "高級感": ["プレミアム", "ラグジュアリー", "上質"],
}


def _random_date(start: datetime, end: datetime) -> datetime:
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


def generate_assets(n: int = 50) -> list[dict]:
    assets = []
    start = datetime(2024, 4, 1)
    end = datetime(2026, 3, 1)

    for i in range(n):
        cat = random.choice(CATEGORIES)
        item = random.choice(ITEMS[cat])
        cat_tags = TAGS_BY_CATEGORY.get(cat, [])
        tags = list(set(random.sample(cat_tags, k=min(3, len(cat_tags))) +
                        random.sample(COMMON_TAGS, k=1)))
        width = random.choice([280, 320, 360, 280, 320])
        height = random.choice([200, 240, 300, 260, 220])
        upload_dt = _random_date(start, end)
        views = random.randint(20, 800)
        downloads = random.randint(0, views // 3)
        asset = {
            "id": f"IMG{i + 1:04d}",
            "title": f"{item}　{cat}スタイル {i + 1:02d}",
            "category": cat,
            "item": item,
            "tags": tags,
            "img_width": width,
            "img_height": height,
            "upload_date": upload_dt,
            "uploader": random.choice(UPLOADERS),
            "views": views,
            "downloads": downloads,
            "size_mb": round(random.uniform(0.4, 12.0), 1),
            "format": random.choice(["JPEG", "PNG", "WebP"]),
            "ai_confidence": round(random.uniform(0.72, 0.99), 2),
            "restricted": random.random() < 0.15,
        }
        # Pre-generate b64 image
        asset["_b64"] = generate_image_b64(cat, item, asset["id"], width, height)
        assets.append(asset)

    return assets


# Module-level cache
_ASSETS: list[dict] | None = None


def get_assets() -> list[dict]:
    global _ASSETS
    if _ASSETS is None:
        _ASSETS = generate_assets(50)
    return _ASSETS


DEMO_USERS = {
    "partner_demo": {"password": "demo1234", "company": "アルファデザイン株式会社", "role": "partner"},
    "admin":        {"password": "admin999", "company": "（管理者）",              "role": "admin"},
}
