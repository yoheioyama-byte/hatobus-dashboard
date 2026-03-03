# はとバス 統合DB基盤 プロトタイプ MVP

分科会4「統合DB基盤」Phase 1（横断可視化）の社内検証用プロトタイプです。
複数ドメインデータを course_id で疑似統合し、意思決定ダッシュボードを提供します。

---

## アーキテクチャ概要

```
CSV生成 → PostgreSQL(raw_*) → 集計テーブル(mart_*) → Streamlit
```

| コンポーネント | 技術        | 役割                         |
|----------------|-------------|------------------------------|
| DB             | PostgreSQL 15 | raw_* / mart_* テーブル格納 |
| ETL            | Python + pandas | CSV生成・投入・集計         |
| ダッシュボード | Streamlit + Plotly | 可視化                 |
| 実行環境       | Docker Compose | ローカル完結              |

---

## ディレクトリ構成

```
hatobus-data-prototype/
├── docker-compose.yml
├── README.md
├── data/                          ← CSV生成先（Git管理外）
└── app/
    ├── Dockerfile
    ├── entrypoint.sh              ← ETL → Streamlit 起動スクリプト
    ├── requirements.txt
    ├── etl/
    │   ├── generate_dummy_data.py  # ダミーCSV生成（偏り・季節性込み）
    │   ├── load_to_postgres.py     # CSV → raw_* 投入（クレンジング付き）
    │   └── transform.py            # mart_course_daily / mart_course_summary 構築
    └── dashboard/
        └── streamlit_app.py        # A/B/C 3タブ ダッシュボード
```

---

## データモデル

### raw テーブル（CSV投入用）
| テーブル           | 主キー                | 説明                      |
|--------------------|-----------------------|---------------------------|
| raw_course_master  | course_id             | コースマスタ               |
| raw_reservations   | reservation_id        | 予約実績                   |
| raw_web_traffic    | (date, course_id)     | Web流入（日次）            |
| raw_surveys        | survey_id             | アンケート回答             |

### mart テーブル（集計済み）
| テーブル             | 粒度              | 説明                                 |
|----------------------|-------------------|--------------------------------------|
| mart_course_daily    | course_id × date  | 全ドメイン結合・日次集計             |
| mart_course_summary  | course_id         | 全期間ロールアップ + NPS 計算済み    |

### NPS 計算方式
```
NPS = (プロモーター数 − デトラクター数) / 総回答数 × 100
プロモーター: NPS 9-10  /  デトラクター: NPS 0-6
```

---

## クイックスタート

### 前提
- Docker Desktop がインストール済みであること
- ポート **5432**（PostgreSQL）・**8501**（Streamlit）が空いていること

### 起動手順

```bash
# 1. リポジトリをクローン or 解凍
cd hatobus-data-prototype

# 2. ビルド & 起動（初回のみビルドに数分かかります）
docker compose up --build

# 3. ブラウザで開く
#    http://localhost:8501
```

起動時に以下が自動実行されます：
1. ダミーデータ生成（CSVを `/data/` に保存）
2. PostgreSQL への投入（クレンジング込み）
3. mart テーブル構築
4. Streamlit 起動

### 停止

```bash
docker compose down
```

DB データも消す場合:

```bash
docker compose down -v
```

---

## データ再生成方法

実データが届いたとき、または再生成したいときは：

```bash
# コンテナが起動中の場合、app コンテナを再起動するだけで ETL が再実行されます
docker compose restart app

# もしくはコンテナ内で個別実行
docker compose exec app python etl/generate_dummy_data.py
docker compose exec app python etl/load_to_postgres.py
docker compose exec app python etl/transform.py
```

### 実データへの差し替え方法

1. 以下の CSV ファイルをフォーマットに合わせて `/data/` に配置してください：
   - `course_master.csv`
   - `reservations.csv`
   - `web_traffic.csv`
   - `surveys.csv`

2. `generate_dummy_data.py` のステップをスキップして投入：

```bash
docker compose exec app python etl/load_to_postgres.py
docker compose exec app python etl/transform.py
```

| CSVカラム       | 型      | 備考                              |
|-----------------|---------|-----------------------------------|
| course_id       | TEXT    | 大文字・スペースなし推奨（自動正規化）|
| reservation_id  | TEXT    | 一意であること                    |
| date            | DATE    | YYYY-MM-DD 形式                   |
| nps             | INT     | 0〜10（個人回答スコア）           |
| satisfaction_score | INT | 1〜5                             |

---

## 画面の見どころ（意思決定でどう使うか）

### タブ A：コース横断一覧

- 期間・エリア・季節タグでフィルタしながら全コースを横並びで比較
- **気づきの例**：
  - 「C003 日光は Web セッション最多だが CVR が極端に低い → LP 改善の余地」
  - 「C005 箱根は流入少なく予約も少ないが、満足度・NPS はトップ → SNS 強化で伸びる」
  - 「C009/C016 春コースは 10〜12 月は完全オフ → 冬版コース追加検討」

### タブ B：優先スコア

- **右上象限**（高CVR × 高売上）が最優先維持コース
- **左上象限**（低CVR × 高売上）は CVR 改善で売上さらに伸ばせる
- **右下象限**（高CVR × 低売上）は流入強化で化ける可能性
- **下位 10** に名前が出るコースは廃止・統合・季節限定化を検討

### タブ C：コース詳細

- 7日移動平均線で外れ値に惑わされずにトレンドを読む
- カテゴリ別アンケート分布で「何が不満か」を特定
- **気づきの例**：
  - 「移動カテゴリのネガが多い → バス座席・渋滞ルートを見直す」
  - 「12 月以降に満足度急落 → 季節要因か、ガイド変更か確認」

---

## データ仕様（ダミーデータのビルトイン偏り）

| パターン          | 該当コース              | 想定ストーリー                    |
|-------------------|-------------------------|-----------------------------------|
| 人気安定          | C001, C002, C007        | 維持・横展開の参考コース          |
| 高流入・低CVR     | C003, C013              | LP・予約フロー改善で売上急伸余地  |
| 低流入・高満足    | C005                    | SNS/広告強化で伸びしろ大          |
| 下降トレンド      | C006, C011              | 早期対策が必要                    |
| 季節オフ（春）    | C009, C016              | 10〜12 月は別コース転換を検討     |
| 季節オフ（夏）    | C004, C010, C014        | 秋冬コンテンツへのリパッケージ    |
| 低パフォーマンス  | C015, C018              | 廃止・統合検討                    |

---

## Phase 2 への展望（さ来季の自動化）

1. **データ取込みの自動化**
   - 各ドメインシステム（予約 / CRM / GA4 / アンケートツール）との API 連携
   - Apache Airflow or Prefect によるデイリー ETL スケジューリング

2. **dbt 導入**
   - `transform.py` の SQL を dbt モデルに移行し、lineage・テスト・ドキュメントを整備
   - mart 層の上に `reporting_*` レイヤーを追加

3. **データ品質監視**
   - dbt tests / Great Expectations による自動バリデーション
   - Slack アラート（CVR 異常値、データ欠損検知）

4. **BI 拡張**
   - Metabase をサイドカーとして追加（ノーコード探索を事業部に開放）
   - Streamlit を「アクション提案 → 承認フロー」付きに拡張

5. **ML 統合（Phase 3）**
   - コース需要予測（時系列 × 天気 × イベントカレンダー）
   - レコメンデーション（過去乗客の多重利用パターンから）

6. **リアルデータ接続時の注意点**
   - course_id 表記ゆれ対策：`load_to_postgres.py` のクレンジング関数を拡張
   - 欠損 course_id の扱い：現状はドロップ → 将来は `UNKNOWN` コース行として保持も検討
   - 個人情報（氏名・メール）を持つアンケートは匿名化レイヤーを raw_ の前段に追加

---

## ローカル PostgreSQL 直接接続

```
Host: localhost
Port: 5432
DB:   hatobus
User: hatobus
Pass: hatobus_pass
```

psql での確認例:

```bash
docker compose exec postgres psql -U hatobus -d hatobus -c "\dt"
docker compose exec postgres psql -U hatobus -d hatobus -c "SELECT * FROM mart_course_summary LIMIT 5;"
```
