import os
import pandas as pd
from datetime import datetime
import efinance as ef
import time

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "hk_stock")
os.makedirs(DATA_DIR, exist_ok=True)


def download_hk_stock_data(stock_code, start_date="20200101", end_date=None):
    if end_date is None:
        end_date = datetime.now().strftime("%Y%m%d")
    try:
        df = ef.stock.get_quote_history(
            stock_code, beg=start_date, end=end_date, klt=101, fqt=1
        )
        if df is not None and len(df) > 0:
            df = df.rename(
                columns={
                    "日期": "date",
                    "开盘": "open",
                    "收盘": "close",
                    "最高": "high",
                    "最低": "low",
                    "成交量": "volume",
                    "成交额": "amount",
                }
            )
            df = df[["date", "open", "close", "high", "low", "volume"]]
            df["date"] = pd.to_datetime(df["date"])
            df = df.sort_values("date")
            file_path = os.path.join(DATA_DIR, f"{stock_code}.csv")
            df.to_csv(file_path, index=False)
            print(f"Downloaded {stock_code}: {len(df)} records")
            return True
    except Exception as e:
        print(f"Error downloading {stock_code}: {e}")
    return False


def main():
    print("=" * 50)
    print("Downloading HK stock data...")
    print("=" * 50)

    sample_stocks = [
        "00700",
        "00941",
        "02318",
        "03690",
        "09988",
        "01810",
        "09999",
        "02628",
    ]

    print("\nDownloading sample HK stocks...")
    for i, stock_code in enumerate(sample_stocks):
        download_hk_stock_data(stock_code)
        time.sleep(0.3)
        if (i + 1) % 5 == 0:
            print(f"Progress: {i + 1}/{len(sample_stocks)}")

    print("\n" + "=" * 50)
    print(f"Download complete! Data saved to: {DATA_DIR}")
    print("=" * 50)


if __name__ == "__main__":
    main()
