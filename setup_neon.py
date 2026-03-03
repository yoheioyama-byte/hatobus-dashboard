"""
setup_neon.py
-------------
ローカルから Neon (クラウド PostgreSQL) にダミーデータを投入するスクリプト。
Streamlit Cloud デプロイ前に一度だけ実行する。

使い方:
  python setup_neon.py \
    --host ep-xxxx.ap-southeast-1.aws.neon.tech \
    --db hatobus \
    --user hatobus_owner \
    --password YOUR_PASSWORD
"""

import argparse
import sys
import os

# ETL scripts are in app/etl/
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "app"))

def main():
    parser = argparse.ArgumentParser(description="Neon DB セットアップ（ETL実行）")
    parser.add_argument("--host",     required=True, help="Neon ホスト名")
    parser.add_argument("--port",     default="5432")
    parser.add_argument("--db",       required=True, help="DB名")
    parser.add_argument("--user",     required=True, help="ユーザー名")
    parser.add_argument("--password", required=True, help="パスワード")
    args = parser.parse_args()

    # Set env vars so ETL scripts pick them up
    os.environ["DB_HOST"]     = args.host
    os.environ["DB_PORT"]     = args.port
    os.environ["DB_NAME"]     = args.db
    os.environ["DB_USER"]     = args.user
    os.environ["DB_PASSWORD"] = args.password
    os.environ["DB_SSLMODE"]  = "require"

    print("=" * 55)
    print(" Neon DB セットアップ開始")
    print(f" Host: {args.host}")
    print(f" DB:   {args.db}")
    print("=" * 55)

    # Step 1: Generate dummy CSVs
    print("\n[1/3] ダミーデータ生成中...")
    from etl.generate_dummy_data import main as gen_main
    gen_main()

    # Step 2: Load raw tables
    print("\n[2/3] raw_* テーブルへロード中...")
    from etl.load_to_postgres import main as load_main
    load_main()

    # Step 3: Build mart tables
    print("\n[3/3] mart_* テーブル構築中...")
    from etl.transform import main as transform_main
    transform_main()

    print("\n" + "=" * 55)
    print(" セットアップ完了！Streamlit Cloud にデプロイできます。")
    print("=" * 55)


if __name__ == "__main__":
    main()
