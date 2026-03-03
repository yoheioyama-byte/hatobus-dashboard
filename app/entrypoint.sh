#!/bin/bash
set -e

echo "================================================"
echo " Hato Bus Integrated DB Prototype - ETL Start"
echo "================================================"

echo "[1/3] Generating dummy data..."
python etl/generate_dummy_data.py

echo "[2/3] Loading data into PostgreSQL..."
python etl/load_to_postgres.py

echo "[3/3] Building mart tables..."
python etl/transform.py

echo "================================================"
echo " ETL complete. Starting Streamlit dashboard..."
echo " Open http://localhost:8501 in your browser"
echo "================================================"

streamlit run dashboard/streamlit_app.py \
  --server.port 8501 \
  --server.address 0.0.0.0 \
  --server.headless true \
  --browser.gatherUsageStats false
