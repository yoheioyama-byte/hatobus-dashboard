"""
Sample data generator for DAM portal prototype.
Images: Picsum Photos (https://picsum.photos) — free, no API key required.
"""

import random
from datetime import datetime, timedelta

random.seed(42)

CATEGORIES = ["リビング", "ダイニング", "寝室", "オフィス", "キッチン", "エントランス", "子供部屋"]

ITEMS = {
    "リビング":     ["ソファ", "センターテーブル", "フロアランプ", "テレビボード", "ラグ"],
    "ダイニング":   ["ダイニングテーブル", "チェア", "食器棚", "ベンチ", "照明"],
    "寝室":         ["ベッドフレーム", "ナイトテーブル", "チェスト", "ウォードローブ", "デスク"],
    "オフィス":     ["デスク", "チェア", "シェルフ", "パーテーション", "ローカビネット"],
    "キッチン":     ["カウンター", "スツール", "収納ラック", "ダイニングセット", "バーワゴン"],
    "エントランス": ["シューズボックス", "ミラー", "コートハンガー", "ベンチ", "サイドボード"],
    "子供部屋":     ["学習デスク", "チェア", "棚", "ベッド", "おもちゃ収納"],
}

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
    "ソファ":    ["カウチ", "ソファー"],
    "ウッド調":  ["木目", "木調", "ウッド"],
    "ホワイト系":["白系", "白基調", "ホワイト"],
    "グレー系":  ["グレー", "灰色系"],
    "ダーク系":  ["ダーク", "濃色", "暗色系"],
    "ナチュラル":["自然素材", "ナチュラル系"],
    "コンパクト":["省スペース", "小型", "コンパクトサイズ"],
    "高級感":    ["プレミアム", "ラグジュアリー", "上質"],
}

# Curated Unsplash photo IDs — interior / furniture photos
# URL: https://images.unsplash.com/photo-{ID}?w=320&h=240&fit=crop&auto=format
_PHOTO_IDS = [
    "1555041469-3523b1dd8e7f",  # sofa living room
    "1493663284031-b7e3aefcae8e",  # living room
    "1560185127-6ed189af02f1",  # bright living room
    "1567016432779-094069958ea5",  # bedroom
    "1586023492125-27b2c045efd3",  # modern bedroom
    "1556020685-ae41abfc9365",  # dining room
    "1449247666642-264389f5d9b1",  # dining table
    "1484154218962-a197022b5858",  # kitchen
    "1556909114-f6e7ad7d3136",  # kitchen interior
    "1497366754035-f200968a6e72",  # office interior
    "1524758631624-e2822e304c36",  # office desk
    "1600210492493-0977d1362931",  # modern living room
    "1600607687939-ce8a6c25118c",  # bedroom interior
    "1616486338812-3dadae4b4ace",  # living room sofa
    "1583847268964-b28dc8f51f92",  # cozy room
    "1585412727609-f4cd7dc7a8f9",  # dining set
    "1591085686350-798c0f9fad5f",  # home office
    "1598300042247-d088f8ab3a91",  # bedroom cozy
    "1631679706909-1844bbd07221",  # kitchen modern
    "1505691938895-1758d7feb511",  # hallway entrance
    "1560448205-4d9b3e6bb6db",  # children room
    "1519710164239-da123dc03ef4",  # scandinavian interior
    "1601084881623-cdf9a8ea532c",  # modern office
    "1567538096630-e1a6dfeeea04",  # luxury bedroom
    "1616593969747-4797dc75033e",  # home interior
    "1564078516393-cf04bd966897",  # wooden furniture
    "1555529669-e69e7aa0ba9a",  # cozy living
    "1616594039964-ae9021a400a0",  # white interior
    "1618221195710-dd6b41faaea6",  # modern room
    "1613977257363-707ba9348227",  # minimalist room
    "1507089947368-19c1da9775ae",  # living room natural
    "1530018607912-eff2daa1bac4",  # wooden desk
    "1567016376408-0226e4d0c1ea",  # bedroom white
    "1484101403633-562f891dc89a",  # home office setup
    "1556228578-8c89e6adf883",  # kitchen clean
    "1533090161767-e6ffed986c88",  # entrance hall
    "1595526051245-4506e0005b69",  # kids room
    "1582582621959-48d27397dc69",  # dining interior
    "1513694203232-719a44e4a38d",  # bedroom cozy 2
    "1600566753190-17f0baa2a6c3",  # modern kitchen
    "1600210491892-03d54c62ecf4",  # living room 2
    "1616047006789-b7af5afb8c20",  # sofa modern
    "1556228453-efd6c1ff04f6",  # kitchen island
    "1598928506311-c55ded91a20c",  # home study
    "1555041469-d438eca8d80a",  # living sofa 2
    "1618221381711-42ca8ab6d908",  # bedroom luxury
    "1523755231516-e43fd2ef8694",  # office clean
    "1600566752355-35792bedcfea",  # interior design
    "1484101403633-562f891dc89a",  # desk workspace
    "1560448205-4d9b3e6bb6db",  # playroom
]


def _random_date(start: datetime, end: datetime) -> datetime:
    return start + timedelta(seconds=random.randint(0, int((end - start).total_seconds())))


def generate_assets(n: int = 50) -> list[dict]:
    assets = []
    start = datetime(2024, 4, 1)
    end   = datetime(2026, 3, 1)

    for i in range(n):
        cat  = random.choice(CATEGORIES)
        item = random.choice(ITEMS[cat])
        cat_tags = TAGS_BY_CATEGORY.get(cat, [])
        tags = list(set(
            random.sample(cat_tags, k=min(3, len(cat_tags))) +
            random.sample(COMMON_TAGS, k=1)
        ))
        # Image dimensions (4:3 ratio variants)
        w, h = random.choice([(320, 240), (360, 270), (280, 210), (320, 240), (340, 255)])
        photo_id = _PHOTO_IDS[i % len(_PHOTO_IDS)]
        base = f"https://images.unsplash.com/photo-{photo_id}"

        upload_dt = _random_date(start, end)
        views     = random.randint(20, 800)
        downloads = random.randint(0, views // 3)

        assets.append({
            "id":           f"IMG{i + 1:04d}",
            "title":        f"{item}　{cat}スタイル {i + 1:02d}",
            "category":     cat,
            "item":         item,
            "tags":         tags,
            "img_width":    w,
            "img_height":   h,
            "img_url":      f"{base}?w={w}&h={h}&fit=crop&auto=format&q=60",
            "img_url_full": f"{base}?w=1200&h=900&fit=crop&auto=format&q=80",
            "upload_date":  upload_dt,
            "uploader":     random.choice(UPLOADERS),
            "views":        views,
            "downloads":    downloads,
            "size_mb":      round(random.uniform(0.4, 12.0), 1),
            "format":       random.choice(["JPEG", "PNG", "WebP"]),
            "ai_confidence":round(random.uniform(0.72, 0.99), 2),
            "restricted":   random.random() < 0.15,
        })

    return assets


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
