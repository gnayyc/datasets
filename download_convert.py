#!/usr/bin/env python3
"""
資料下載與轉檔腳本
Data Download and Conversion Script

從 data.gov.tw 下載資料並轉換為指定格式
Downloads data from data.gov.tw and converts to specified format
"""

import os
import sys
import json
import logging
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
import requests
import pandas as pd
from dotenv import load_dotenv

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_download.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class DataDownloader:
    """資料下載和轉檔類別"""

    def __init__(self, config_path: str = '.env'):
        """初始化下載器"""
        load_dotenv(config_path)

        self.dataset_id = os.getenv('DATASET_ID', '151955')
        self.download_url = os.getenv('DOWNLOAD_URL')
        self.output_dir = Path(os.getenv('OUTPUT_DIR', './data'))
        self.output_format = os.getenv('OUTPUT_FORMAT', 'csv')
        self.retention_days = int(os.getenv('RETENTION_DAYS', '30'))

        # 建立輸出目錄
        self.output_dir.mkdir(parents=True, exist_ok=True)

        logger.info(f"初始化完成 - 資料集 ID: {self.dataset_id}")

    def get_download_urls(self) -> list[dict]:
        """
        從 data.gov.tw API 取得下載連結
        若無法取得，返回空列表並記錄錯誤
        """
        try:
            # 嘗試使用 data.gov.tw API
            api_url = f"https://data.gov.tw/api/v2/rest/dataset/{self.dataset_id}"

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(api_url, headers=headers, timeout=30)
            response.raise_for_status()

            data = response.json()

            # 解析回應取得下載連結
            download_urls = []
            if 'distribution' in data:
                for dist in data['distribution']:
                    download_urls.append({
                        'url': dist.get('downloadURL') or dist.get('accessURL'),
                        'format': dist.get('format', 'unknown'),
                        'title': dist.get('title', 'untitled')
                    })

            logger.info(f"找到 {len(download_urls)} 個下載連結")
            return download_urls

        except Exception as e:
            logger.error(f"無法從 API 取得下載連結: {e}")

            # 如果有設定直接下載 URL，使用它
            if self.download_url:
                logger.info(f"使用設定檔中的 URL: {self.download_url}")
                return [{
                    'url': self.download_url,
                    'format': 'unknown',
                    'title': f'dataset_{self.dataset_id}'
                }]

            return []

    def download_file(self, url: str, filename: str) -> Optional[Path]:
        """下載檔案"""
        try:
            logger.info(f"開始下載: {url}")

            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }

            response = requests.get(url, headers=headers, timeout=60, stream=True)
            response.raise_for_status()

            # 儲存原始檔案
            raw_dir = self.output_dir / 'raw'
            raw_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            file_path = raw_dir / f"{filename}_{timestamp}.dat"

            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)

            logger.info(f"下載完成: {file_path}")
            return file_path

        except Exception as e:
            logger.error(f"下載失敗: {e}")
            return None

    def detect_format(self, file_path: Path) -> str:
        """偵測檔案格式"""
        try:
            # 嘗試讀取前幾個字節判斷格式
            with open(file_path, 'rb') as f:
                header = f.read(8)

            # 檢查常見格式
            if header.startswith(b'PK'):
                return 'excel'  # Excel 或 ZIP
            elif header.startswith(b'{') or header.startswith(b'['):
                return 'json'
            elif b',' in header or b'\t' in header:
                return 'csv'
            else:
                return 'unknown'

        except Exception as e:
            logger.error(f"無法偵測檔案格式: {e}")
            return 'unknown'

    def convert_data(self, input_path: Path, output_format: str = None) -> Optional[Path]:
        """轉換資料格式"""
        if output_format is None:
            output_format = self.output_format

        try:
            logger.info(f"開始轉換: {input_path} -> {output_format}")

            # 偵測輸入格式
            detected_format = self.detect_format(input_path)
            logger.info(f"偵測到格式: {detected_format}")

            # 讀取資料
            df = None

            # 嘗試不同的讀取方法
            try:
                # 嘗試 CSV
                df = pd.read_csv(input_path, encoding='utf-8')
            except:
                try:
                    df = pd.read_csv(input_path, encoding='big5')
                except:
                    try:
                        # 嘗試 JSON
                        df = pd.read_json(input_path)
                    except:
                        try:
                            # 嘗試 Excel
                            df = pd.read_excel(input_path)
                        except Exception as e:
                            logger.error(f"無法讀取檔案: {e}")
                            return None

            if df is None or df.empty:
                logger.warning("讀取的資料為空")
                return None

            logger.info(f"成功讀取 {len(df)} 筆資料")

            # 輸出檔案
            converted_dir = self.output_dir / 'converted'
            converted_dir.mkdir(exist_ok=True)

            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            base_name = f"dataset_{self.dataset_id}_{timestamp}"

            # 根據指定格式輸出
            if output_format == 'csv':
                output_path = converted_dir / f"{base_name}.csv"
                df.to_csv(output_path, index=False, encoding='utf-8-sig')

            elif output_format == 'json':
                output_path = converted_dir / f"{base_name}.json"
                df.to_json(output_path, orient='records', force_ascii=False, indent=2)

            elif output_format == 'excel':
                output_path = converted_dir / f"{base_name}.xlsx"
                df.to_excel(output_path, index=False, engine='openpyxl')

            elif output_format == 'parquet':
                output_path = converted_dir / f"{base_name}.parquet"
                df.to_parquet(output_path, index=False)

            else:
                logger.error(f"不支援的輸出格式: {output_format}")
                return None

            logger.info(f"轉檔完成: {output_path}")

            # 建立最新版本的軟連結
            latest_link = converted_dir / f"latest.{output_format}"
            if latest_link.exists():
                latest_link.unlink()
            latest_link.symlink_to(output_path.name)

            return output_path

        except Exception as e:
            logger.error(f"轉換失敗: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return None

    def cleanup_old_files(self):
        """清理過期的檔案"""
        if self.retention_days <= 0:
            return

        try:
            cutoff_date = datetime.now() - timedelta(days=self.retention_days)
            removed_count = 0

            for subdir in ['raw', 'converted']:
                dir_path = self.output_dir / subdir
                if not dir_path.exists():
                    continue

                for file_path in dir_path.iterdir():
                    if file_path.is_symlink():
                        continue

                    if file_path.stat().st_mtime < cutoff_date.timestamp():
                        file_path.unlink()
                        removed_count += 1
                        logger.info(f"已刪除過期檔案: {file_path}")

            if removed_count > 0:
                logger.info(f"清理完成，共刪除 {removed_count} 個檔案")

        except Exception as e:
            logger.error(f"清理檔案時發生錯誤: {e}")

    def run(self) -> bool:
        """執行下載和轉檔流程"""
        logger.info("=" * 60)
        logger.info("開始執行資料下載與轉檔")
        logger.info("=" * 60)

        try:
            # 取得下載連結
            download_urls = self.get_download_urls()

            if not download_urls:
                logger.error("找不到可用的下載連結，請檢查設定")
                return False

            # 下載並轉換每個檔案
            success = False
            for idx, item in enumerate(download_urls):
                url = item['url']
                title = item.get('title', f'file_{idx}')

                # 清理檔名
                safe_title = "".join(c for c in title if c.isalnum() or c in ('_', '-'))

                # 下載檔案
                downloaded_file = self.download_file(url, safe_title)

                if downloaded_file:
                    # 轉換格式
                    converted_file = self.convert_data(downloaded_file)

                    if converted_file:
                        success = True

            # 清理舊檔案
            self.cleanup_old_files()

            if success:
                logger.info("執行完成！")
            else:
                logger.warning("執行完成，但沒有成功處理任何檔案")

            return success

        except Exception as e:
            logger.error(f"執行過程發生錯誤: {e}")
            import traceback
            logger.error(traceback.format_exc())
            return False


def main():
    """主程式"""
    config_file = '.env' if os.path.exists('.env') else '.env.example'

    if not os.path.exists(config_file):
        logger.error("找不到設定檔，請建立 .env 檔案")
        sys.exit(1)

    downloader = DataDownloader(config_file)
    success = downloader.run()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
