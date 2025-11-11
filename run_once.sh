#!/bin/bash
# 使用 uv 執行一次下載
# Run download once with uv

set -e

echo "正在執行單次資料下載..."
echo "Running one-time data download..."

# 安裝相依套件（如果需要）
if [ ! -d ".venv" ]; then
    echo "建立虛擬環境..."
    uv venv
fi

echo "同步相依套件..."
uv sync

# 執行下載
echo "執行下載..."
uv run python download_convert.py
