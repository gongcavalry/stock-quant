import os
import pandas as pd
from pathlib import Path
import shutil

PROJECT_DIR = Path(__file__).parent.parent
DATA_DIR = PROJECT_DIR / "data"
CN_STOCK_DATA = DATA_DIR / "cn_stock"
HK_STOCK_DATA = DATA_DIR / "hk_stock"
QLIB_DATA_DIR = PROJECT_DIR / "qlib_data"


def setup_qlib_data_dir():
    qlib_dir = PROJECT_DIR / "qlib_data" / "cn_stocks"
    qlib_dir.mkdir(parents=True, exist_ok=True)
    return qlib_dir


def convert_single_stock(csv_path, output_dir, market="cn"):
    try:
        df = pd.read_csv(csv_path)
        required_cols = ["date", "open", "close", "high", "low", "volume"]
        df = df[required_cols].copy()
        df["date"] = pd.to_datetime(df["date"]).astype(str)
        df = df.rename(
            columns={
                "date": "date",
                "open": "$open",
                "close": "$close",
                "high": "$high",
                "low": "$low",
                "volume": "$volume",
            }
        )
        stock_code = csv_path.stem
        output_file = output_dir / f"{stock_code}.data"
        df.to_csv(output_file, index=False, sep="\t")
        return True
    except Exception as e:
        print(f"Error converting {csv_path}: {e}")
        return False


def convert_market_data(market="cn"):
    if market == "cn":
        source_dir = CN_STOCK_DATA
        market_name = "cn_stocks"
    else:
        source_dir = HK_STOCK_DATA
        market_name = "hk_stocks"

    if not source_dir.exists():
        print(f"Source directory {source_dir} does not exist.")
        return

    output_dir = QLIB_DATA_DIR / market_name / "1day"
    output_dir.mkdir(parents=True, exist_ok=True)

    csv_files = list(source_dir.glob("*.csv"))
    csv_files = [f for f in csv_files if not f.name.startswith("index_")]

    success_count = 0
    for i, csv_file in enumerate(csv_files):
        if convert_single_stock(csv_file, output_dir, market):
            success_count += 1
        if (i + 1) % 100 == 0:
            print(f"Progress: {i + 1}/{len(csv_files)}")

    print(f"Converted {success_count}/{len(csv_files)} files for {market_name}")

    instruments_file = output_dir.parent / "instruments" / "all.txt"
    instruments_file.parent.mkdir(parents=True, exist_ok=True)

    stock_codes = [f.stem for f in csv_files if not f.name.startswith("index_")]
    with open(instruments_file, "w") as f:
        for code in stock_codes:
            f.write(f"{code}\t{market}\n")

    print(f"Created instruments file: {instruments_file}")


def main():
    print("Converting data to Qlib format...")
    convert_market_data("cn")
    convert_market_data("hk")
    print("Done!")


if __name__ == "__main__":
    main()
