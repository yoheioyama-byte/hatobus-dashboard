"""
generate_dummy_data.py
----------------------
Generates dummy CSV data for the Hato Bus integrated DB prototype.

Data period  : 2024-10-01 to 2024-12-31  (93 days, covering autumn→winter)
Courses      : 20 courses with varied popularity / quality profiles
Biases built in:
  - Popular stable courses (C001, C002, C007)
  - High traffic but low CVR (C003, C013) → conversion opportunity
  - Low traffic but high satisfaction (C005) → marketing opportunity
  - Seasonal courses that look bad in Oct-Dec (C009 spring, C010/C014 summer)
  - Declining courses (C006, C011) with downward trend
  - Consistently poor performers (C015, C018, C020) → review candidates
"""

import os
import uuid
import random
import numpy as np
import pandas as pd
from datetime import date, timedelta

# ── Reproducibility ─────────────────────────────────────────────────────────
SEED = 42
np.random.seed(SEED)
random.seed(SEED)

DATA_DIR = os.environ.get("DATA_DIR", "/data")
os.makedirs(DATA_DIR, exist_ok=True)

START_DATE = date(2024, 10, 1)
END_DATE   = date(2024, 12, 31)
DATES      = [START_DATE + timedelta(days=i)
              for i in range((END_DATE - START_DATE).days + 1)]

# ── Course master ────────────────────────────────────────────────────────────
COURSES = [
    {"course_id": "C001", "course_name": "浅草・スカイツリー半日コース",       "area": "東京",  "duration_hours": 4.0,  "season_tag": "通年", "price": 4500},
    {"course_id": "C002", "course_name": "鎌倉・江ノ島散策コース",             "area": "神奈川","duration_hours": 7.5,  "season_tag": "通年", "price": 7800},
    {"course_id": "C003", "course_name": "日光東照宮参拝コース",               "area": "栃木",  "duration_hours": 8.0,  "season_tag": "通年", "price": 9800},
    {"course_id": "C004", "course_name": "富士山五合目・河口湖コース",         "area": "山梨",  "duration_hours": 9.0,  "season_tag": "夏",   "price": 8900},
    {"course_id": "C005", "course_name": "箱根芦ノ湖遊覧コース",               "area": "神奈川","duration_hours": 8.5,  "season_tag": "通年", "price": 11000},
    {"course_id": "C006", "course_name": "川越小江戸めぐりコース",             "area": "埼玉",  "duration_hours": 5.5,  "season_tag": "通年", "price": 5800},
    {"course_id": "C007", "course_name": "横浜中華街グルメ半日コース",         "area": "神奈川","duration_hours": 4.5,  "season_tag": "通年", "price": 6200},
    {"course_id": "C008", "course_name": "成田山・銚子犬吠埼コース",           "area": "千葉",  "duration_hours": 8.0,  "season_tag": "通年", "price": 8500},
    {"course_id": "C009", "course_name": "水戸偕楽園・梅まつりコース",         "area": "茨城",  "duration_hours": 7.5,  "season_tag": "春",   "price": 7200},
    {"course_id": "C010", "course_name": "那須高原リゾートコース",             "area": "栃木",  "duration_hours": 9.0,  "season_tag": "夏",   "price": 12000},
    {"course_id": "C011", "course_name": "秩父・長瀞ライン下りコース",         "area": "埼玉",  "duration_hours": 7.0,  "season_tag": "秋",   "price": 7500},
    {"course_id": "C012", "course_name": "高尾山ハイキングコース",             "area": "東京",  "duration_hours": 6.0,  "season_tag": "秋",   "price": 4800},
    {"course_id": "C013", "course_name": "お台場・豊洲市場コース",             "area": "東京",  "duration_hours": 5.0,  "season_tag": "通年", "price": 5500},
    {"course_id": "C014", "course_name": "伊豆下田・白浜海岸コース",           "area": "静岡",  "duration_hours": 10.0, "season_tag": "夏",   "price": 13500},
    {"course_id": "C015", "course_name": "軽井沢・旧碓氷峠コース",             "area": "長野",  "duration_hours": 9.5,  "season_tag": "夏",   "price": 14800},
    {"course_id": "C016", "course_name": "房総フラワーライン菜の花コース",     "area": "千葉",  "duration_hours": 7.0,  "season_tag": "春",   "price": 6800},
    {"course_id": "C017", "course_name": "上野公園・国立博物館コース",         "area": "東京",  "duration_hours": 3.5,  "season_tag": "通年", "price": 3800},
    {"course_id": "C018", "course_name": "奥多摩・鳩ノ巣渓谷コース",           "area": "東京",  "duration_hours": 7.0,  "season_tag": "秋",   "price": 5200},
    {"course_id": "C019", "course_name": "よみうりランド送迎コース",           "area": "東京",  "duration_hours": 2.5,  "season_tag": "通年", "price": 2800},
    {"course_id": "C020", "course_name": "熱海温泉日帰りコース",               "area": "静岡",  "duration_hours": 8.5,  "season_tag": "冬",   "price": 11500},
]

# ── Course profiles ──────────────────────────────────────────────────────────
# pop      : base occupancy rate (0-1)
# sat      : base satisfaction level (0-1)
# traffic  : relative web sessions scale (0-1)
# cvr      : conversion rate (0-1)
# trend    : monthly multiplier (>1 growing, <1 declining)
# NOTE:  trend applied per-day linearly over the 93-day period
COURSE_PROFILES = {
    "C001": {"pop": 0.88, "sat": 0.86, "traffic": 0.85, "cvr": 0.19, "trend": 1.00},  # 人気安定
    "C002": {"pop": 0.82, "sat": 0.81, "traffic": 0.80, "cvr": 0.17, "trend": 1.00},  # 人気安定
    "C003": {"pop": 0.58, "sat": 0.74, "traffic": 0.92, "cvr": 0.05, "trend": 1.00},  # 高流入・低CVR
    "C004": {"pop": 0.42, "sat": 0.69, "traffic": 0.60, "cvr": 0.11, "trend": 1.00},  # 夏季オフ
    "C005": {"pop": 0.44, "sat": 0.91, "traffic": 0.28, "cvr": 0.23, "trend": 1.00},  # 低流入・高満足
    "C006": {"pop": 0.68, "sat": 0.63, "traffic": 0.64, "cvr": 0.12, "trend": 0.84},  # 下降中
    "C007": {"pop": 0.79, "sat": 0.78, "traffic": 0.74, "cvr": 0.18, "trend": 1.06},  # 緩やか成長
    "C008": {"pop": 0.46, "sat": 0.67, "traffic": 0.44, "cvr": 0.11, "trend": 0.97},
    "C009": {"pop": 0.18, "sat": 0.70, "traffic": 0.22, "cvr": 0.09, "trend": 1.00},  # 春→秋冬は超低調
    "C010": {"pop": 0.32, "sat": 0.72, "traffic": 0.48, "cvr": 0.09, "trend": 1.00},  # 夏→秋冬低調
    "C011": {"pop": 0.52, "sat": 0.61, "traffic": 0.54, "cvr": 0.10, "trend": 0.79},  # 秋ピーク後下降
    "C012": {"pop": 0.56, "sat": 0.76, "traffic": 0.62, "cvr": 0.14, "trend": 1.00},  # 秋コース
    "C013": {"pop": 0.51, "sat": 0.71, "traffic": 0.72, "cvr": 0.07, "trend": 1.00},  # 高流入・低CVR
    "C014": {"pop": 0.28, "sat": 0.54, "traffic": 0.34, "cvr": 0.08, "trend": 0.90},  # 夏→秋冬低調
    "C015": {"pop": 0.24, "sat": 0.49, "traffic": 0.29, "cvr": 0.07, "trend": 0.83},  # 低パフォーマンス
    "C016": {"pop": 0.22, "sat": 0.74, "traffic": 0.42, "cvr": 0.11, "trend": 1.00},  # 春季オフ
    "C017": {"pop": 0.62, "sat": 0.73, "traffic": 0.66, "cvr": 0.13, "trend": 1.00},
    "C018": {"pop": 0.31, "sat": 0.61, "traffic": 0.34, "cvr": 0.08, "trend": 0.95},  # 秋ピーク後低調
    "C019": {"pop": 0.64, "sat": 0.67, "traffic": 0.54, "cvr": 0.15, "trend": 1.01},
    "C020": {"pop": 0.38, "sat": 0.59, "traffic": 0.41, "cvr": 0.08, "trend": 1.03},  # 冬向け
}

# ── Sample survey texts ──────────────────────────────────────────────────────
POSITIVE_TEXTS = {
    "案内": [
        "ガイドの説明が非常に丁寧でわかりやすかった",
        "スタッフの対応が素晴らしく安心できた",
        "ガイドさんが面白いエピソードを沢山話してくれた",
        "案内が分かりやすく迷わず観光できた",
    ],
    "内容": [
        "見どころが多く充実した内容だった",
        "予想以上に楽しめて大満足",
        "歴史を学びながら観光できてよかった",
        "コースの組み合わせが絶妙だった",
    ],
    "食事": [
        "昼食が美味しく量も十分だった",
        "地元食材を使った料理が印象的だった",
        "食事会場の雰囲気も良かった",
    ],
    "移動": [
        "バスが清潔で快適だった",
        "移動中の景色が綺麗だった",
        "ほぼ定刻通りで運行されていた",
    ],
    "価格": [
        "価格以上の価値があった",
        "コスパが良く大満足",
        "また参加したいと思える価格設定だった",
    ],
}

NEGATIVE_TEXTS = {
    "案内": [
        "ガイドの声が小さく聞き取りにくかった",
        "説明がやや物足りなかった",
        "もう少し詳しい説明が欲しかった",
    ],
    "内容": [
        "観光時間が短すぎた",
        "期待していたほど見応えがなかった",
        "写真を撮る時間がもっと欲しかった",
        "コース内容が宣伝と少し違った",
    ],
    "食事": [
        "昼食の量が少なかった",
        "食事の品質が値段に見合わなかった",
        "アレルギー対応の選択肢が少なかった",
    ],
    "移動": [
        "バスの乗り心地が良くなかった",
        "移動時間が思ったより長く疲れた",
        "渋滞で予定が大幅に遅れた",
    ],
    "価格": [
        "価格の割に内容が薄かった",
        "追加費用が多く割高に感じた",
        "もう少し安ければ参加しやすい",
    ],
}

CATEGORIES = list(POSITIVE_TEXTS.keys())


# ── Helper functions ─────────────────────────────────────────────────────────
def seasonal_factor(d: date, season_tag: str) -> float:
    """Return a multiplier based on date and course season."""
    m = d.month
    if season_tag == "通年":
        return 1.0
    elif season_tag == "春":
        # Oct-Dec (our period) is deeply off-season for spring courses
        return 0.15 if m in [10, 11, 12] else 1.0
    elif season_tag == "夏":
        # Oct is shoulder, Nov-Dec is off-season
        return {10: 0.45, 11: 0.20, 12: 0.15}.get(m, 1.0)
    elif season_tag == "秋":
        # Oct-Nov peak, Dec drops
        return {10: 1.0, 11: 0.90, 12: 0.40}.get(m, 1.0)
    elif season_tag == "冬":
        # Dec is peak, Oct-Nov is shoulder
        return {10: 0.55, 11: 0.70, 12: 1.0}.get(m, 1.0)
    return 1.0


def trend_factor(day_idx: int, trend: float, total_days: int = 93) -> float:
    """Linear trend from 1.0 at day 0 to trend at the last day."""
    return 1.0 + (trend - 1.0) * (day_idx / total_days)


def clip(val, lo, hi):
    return max(lo, min(hi, val))


# ── Generate course_master ───────────────────────────────────────────────────
def generate_course_master() -> pd.DataFrame:
    df = pd.DataFrame(COURSES)
    print(f"  course_master: {len(df)} rows")
    return df


# ── Generate reservations ────────────────────────────────────────────────────
def generate_reservations() -> pd.DataFrame:
    rows = []
    course_map = {c["course_id"]: c for c in COURSES}
    total_days = len(DATES)

    for day_idx, d in enumerate(DATES):
        for cid, prof in COURSE_PROFILES.items():
            sf = seasonal_factor(d, course_map[cid]["season_tag"])
            tf = trend_factor(day_idx, prof["trend"], total_days)
            run_prob = prof["pop"] * sf * tf

            # Weekends have higher probability
            if d.weekday() >= 5:  # Sat/Sun
                run_prob = min(1.0, run_prob * 1.35)

            if np.random.random() > run_prob:
                continue  # course not run on this day

            price = course_map[cid]["price"]
            base_pax = prof["pop"] * 38
            passengers = int(clip(
                np.random.normal(base_pax * sf * tf, base_pax * 0.22),
                4, 55
            ))
            # Revenue: price × passengers with small discount noise
            discount = np.random.uniform(0.92, 1.02)
            revenue = round(price * passengers * discount, -2)  # round to 100 yen

            rows.append({
                "reservation_id": f"R{str(uuid.uuid4())[:8].upper()}",
                "course_id": cid,
                "date": d.isoformat(),
                "passengers": passengers,
                "revenue": int(revenue),
            })

    df = pd.DataFrame(rows)
    print(f"  reservations: {len(df)} rows")
    return df


# ── Generate web_traffic ─────────────────────────────────────────────────────
def generate_web_traffic() -> pd.DataFrame:
    rows = []
    course_map = {c["course_id"]: c for c in COURSES}
    total_days = len(DATES)

    for day_idx, d in enumerate(DATES):
        for cid, prof in COURSE_PROFILES.items():
            sf = seasonal_factor(d, course_map[cid]["season_tag"])
            tf = trend_factor(day_idx, prof["trend"], total_days)

            base_sessions = prof["traffic"] * 140
            sessions = int(clip(
                np.random.normal(base_sessions * sf * tf, base_sessions * 0.28),
                3, 600
            ))

            # CVR: some courses have structurally low CVR (C003, C013)
            cvr_noise = np.random.normal(1.0, 0.15)
            cvr = clip(prof["cvr"] * cvr_noise * sf, 0.005, 0.50)
            cv = int(sessions * cvr)
            cvr_actual = round(cv / max(sessions, 1), 4)

            rows.append({
                "date": d.isoformat(),
                "course_id": cid,
                "sessions": sessions,
                "cv": cv,
                "cvr": cvr_actual,
            })

    df = pd.DataFrame(rows)
    print(f"  web_traffic: {len(df)} rows")
    return df


# ── Generate surveys ─────────────────────────────────────────────────────────
def generate_surveys(reservations: pd.DataFrame) -> pd.DataFrame:
    rows = []
    course_map = {c["course_id"]: c for c in COURSES}
    survey_counter = 1

    # Group reservations by course+date to attach surveys to actual run days
    for _, res_row in reservations.iterrows():
        cid = res_row["course_id"]
        d   = res_row["date"]
        pax = res_row["passengers"]
        prof = COURSE_PROFILES[cid]

        # Survey response rate ~30-70% of passengers, at least 1
        response_rate = np.random.uniform(0.08, 0.22)
        num_surveys = max(1, int(pax * response_rate))
        num_surveys = min(num_surveys, 12)

        sf = seasonal_factor(
            date.fromisoformat(d),
            course_map[cid]["season_tag"]
        )

        for _ in range(num_surveys):
            # NPS score (0-10): scaled by satisfaction profile
            nps_mean = prof["sat"] * 7.5 + 1.5  # range roughly 3-9
            nps_mean *= sf  # off-season dips in quality perception
            nps_mean = clip(nps_mean, 1, 10)
            nps = int(clip(round(np.random.normal(nps_mean, 1.8)), 0, 10))

            # Satisfaction (1-5)
            sat_mean = prof["sat"] * 3.5 + 1.0
            sat_mean *= max(0.7, sf)
            sat = int(clip(round(np.random.normal(sat_mean, 0.7)), 1, 5))

            category = random.choice(CATEGORIES)

            # Select text tone based on NPS
            if nps >= 8:
                text = random.choice(POSITIVE_TEXTS[category])
            elif nps <= 5:
                text = random.choice(NEGATIVE_TEXTS[category])
            else:
                # Neutral: mix
                pool = POSITIVE_TEXTS[category] + NEGATIVE_TEXTS[category]
                text = random.choice(pool)

            rows.append({
                "survey_id": f"S{survey_counter:06d}",
                "course_id": cid,
                "date": d,
                "nps": nps,
                "satisfaction_score": sat,
                "category": category,
                "text": text,
            })
            survey_counter += 1

    df = pd.DataFrame(rows)
    print(f"  surveys: {len(df)} rows")
    return df


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    print("[generate_dummy_data] Starting data generation...")

    cm = generate_course_master()
    res = generate_reservations()
    wt = generate_web_traffic()
    sv = generate_surveys(res)

    cm.to_csv(f"{DATA_DIR}/course_master.csv",  index=False, encoding="utf-8")
    res.to_csv(f"{DATA_DIR}/reservations.csv",  index=False, encoding="utf-8")
    wt.to_csv(f"{DATA_DIR}/web_traffic.csv",    index=False, encoding="utf-8")
    sv.to_csv(f"{DATA_DIR}/surveys.csv",         index=False, encoding="utf-8")

    print(f"[generate_dummy_data] Done. Files saved to {DATA_DIR}/")


if __name__ == "__main__":
    main()
