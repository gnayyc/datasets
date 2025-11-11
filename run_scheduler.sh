#!/bin/bash
# 使用 uv 執行排程器
# Run scheduler with uv

set -e

echo "正在啟動資料下載排程器..."
echo "Starting data download scheduler..."

# 安裝相依套件（如果需要）
if [ ! -d ".venv" ]; then
    echo "建立虛擬環境..."
    uv venv
fi

echo "同步相依套件..."
uv sync

# 執行排程器
echo "執行排程器..."
uv run python scheduler.py
