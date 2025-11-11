#!/usr/bin/env python3
"""
定期執行排程器
Periodic Execution Scheduler

使用 schedule 套件定期執行資料下載任務
Uses schedule package to periodically execute data download tasks
"""

import os
import time
import logging
import schedule
from dotenv import load_dotenv
from download_convert import DataDownloader

# 設定日誌
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


def job():
    """執行下載任務"""
    logger.info("排程觸發：開始執行下載任務")
    try:
        downloader = DataDownloader()
        success = downloader.run()

        if success:
            logger.info("排程任務執行成功")
        else:
            logger.warning("排程任務執行失敗")

    except Exception as e:
        logger.error(f"排程任務執行時發生錯誤: {e}")


def main():
    """主程式"""
    # 載入設定
    load_dotenv()

    schedule_time = os.getenv('SCHEDULE_TIME', '09:00')

    logger.info(f"排程器啟動，將於每天 {schedule_time} 執行")

    # 設定排程
    schedule.every().day.at(schedule_time).do(job)

    # 選項：也可以設定每隔幾小時執行
    # schedule.every(6).hours.do(job)

    # 選項：每隔幾分鐘執行（測試用）
    # schedule.every(5).minutes.do(job)

    # 立即執行一次
    logger.info("立即執行一次初始化任務")
    job()

    # 持續運行
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)  # 每分鐘檢查一次

    except KeyboardInterrupt:
        logger.info("收到中斷信號，排程器停止")


if __name__ == '__main__':
    main()
