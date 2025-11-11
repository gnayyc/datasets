# Datasets

Public datasets repository

## 資料下載與轉檔系統

這是一個自動化工具，用於定期從 [data.gov.tw](https://data.gov.tw/dataset/151955) 下載資料並轉換為指定格式。

### 功能特色

- 🔄 自動下載資料集
- 📊 支援多種格式轉換（CSV、JSON、Excel、Parquet）
- ⏰ 定期執行排程
- 🗂️ 自動清理過期檔案
- 📝 完整的日誌記錄
- 🔧 使用 uv 進行套件管理

### 快速開始

#### 1. 安裝相依套件

系統已安裝 `uv`，無需額外安裝。

#### 2. 設定環境變數

複製範例設定檔並編輯：

```bash
cp .env.example .env
```

編輯 `.env` 檔案，設定以下參數：

```bash
# 資料集 ID
DATASET_ID=151955

# 下載 URL（需從網站取得實際下載連結）
DOWNLOAD_URL=https://data.gov.tw/dataset/151955

# 輸出資料夾
OUTPUT_DIR=./data

# 輸出格式 (csv, json, excel, parquet)
OUTPUT_FORMAT=csv

# 定期執行時間（24小時制，格式：HH:MM）
SCHEDULE_TIME=09:00

# 保留歷史資料天數（0 表示不刪除）
RETENTION_DAYS=30
```

**重要**：你需要從 [data.gov.tw 網站](https://data.gov.tw/dataset/151955) 取得實際的下載連結，並填入 `DOWNLOAD_URL` 欄位。

#### 3. 執行方式

##### 方式 A：單次執行

```bash
chmod +x run_once.sh
./run_once.sh
```

##### 方式 B：使用內建排程器（持續運行）

```bash
chmod +x run_scheduler.sh
./run_scheduler.sh
```

這會啟動一個持續運行的排程器，在指定時間自動執行下載。

##### 方式 C：使用 crontab（推薦）

```bash
# 編輯 crontab
crontab -e

# 加入以下行（每天早上 9:00 執行）
0 9 * * * cd /home/user/datasets && /bin/bash run_once.sh >> scheduler.log 2>&1
```

更多範例請參考 `crontab.example` 檔案。

##### 方式 D：使用 systemd service（系統服務）

```bash
# 複製 service 檔案
sudo cp data-downloader.service /etc/systemd/system/

# 重新載入 systemd
sudo systemctl daemon-reload

# 啟動服務
sudo systemctl start data-downloader

# 設定開機自動啟動
sudo systemctl enable data-downloader

# 查看狀態
sudo systemctl status data-downloader
```

### 目錄結構

執行後會產生以下目錄結構：

```
datasets/
├── data/                      # 資料目錄
│   ├── raw/                  # 原始下載檔案
│   │   └── dataset_*.dat
│   └── converted/            # 轉換後的檔案
│       ├── dataset_*.csv
│       └── latest.csv        # 最新版本的符號連結
├── download_convert.py       # 下載和轉檔主程式
├── scheduler.py              # 排程器
├── run_once.sh              # 單次執行腳本
├── run_scheduler.sh         # 排程器執行腳本
├── data_download.log        # 下載日誌
├── scheduler.log            # 排程器日誌
└── .env                     # 環境變數設定
```

### 取得下載連結

由於 data.gov.tw 的資料集頁面可能需要手動操作，請依照以下步驟取得實際的下載連結：

1. 前往 https://data.gov.tw/dataset/151955
2. 點擊「下載」按鈕
3. 複製實際的下載連結（通常是 CSV、JSON 或 Excel 檔案）
4. 將連結填入 `.env` 檔案的 `DOWNLOAD_URL` 欄位

### 日誌查看

```bash
# 查看下載日誌
tail -f data_download.log

# 查看排程器日誌
tail -f scheduler.log
```

### 手動測試

如果想直接使用 Python 執行：

```bash
# 單次執行
uv run python download_convert.py

# 啟動排程器
uv run python scheduler.py
```

### 疑難排解

#### 問題：無法取得下載連結

確認 `.env` 檔案中的 `DOWNLOAD_URL` 是否正確設定為實際的檔案下載連結。

#### 問題：格式轉換失敗

腳本會自動嘗試多種編碼方式（UTF-8、Big5）和格式（CSV、JSON、Excel），如果仍然失敗，請檢查原始檔案格式。

#### 問題：排程未執行

- 使用 crontab：執行 `crontab -l` 確認排程已設定
- 使用 systemd：執行 `sudo systemctl status data-downloader` 查看服務狀態
- 檢查日誌檔案是否有錯誤訊息

### 進階設定

#### 修改輸出格式

在 `.env` 中修改 `OUTPUT_FORMAT`：

- `csv`：逗號分隔值（預設）
- `json`：JSON 格式
- `excel`：Excel 檔案（.xlsx）
- `parquet`：Parquet 列式儲存格式

#### 調整執行頻率

修改 `.env` 中的 `SCHEDULE_TIME` 或編輯 `scheduler.py` 中的排程設定：

```python
# 每 6 小時執行一次
schedule.every(6).hours.do(job)

# 每天特定時間執行
schedule.every().day.at("09:00").do(job)

# 每週一執行
schedule.every().monday.at("08:00").do(job)
```

### 技術細節

- **語言**：Python 3.9+
- **套件管理**：uv
- **主要套件**：
  - requests：下載檔案
  - pandas：資料處理和格式轉換
  - schedule：排程管理
  - python-dotenv：環境變數管理

### 授權

Public Domain
