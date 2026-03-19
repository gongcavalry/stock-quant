import qlib
from qlib.data import D
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).parent.parent
CN_STOCK_DATA = PROJECT_DIR / "data" / "cn_stock"


def test_data_files():
    print("=" * 50)
    print("Checking downloaded data files...")
    print("=" * 50)

    if not CN_STOCK_DATA.exists():
        print(f"Data directory not found: {CN_STOCK_DATA}")
        return

    csv_files = list(CN_STOCK_DATA.glob("*.csv"))
    print(f"Found {len(csv_files)} data files in {CN_STOCK_DATA}")

    if csv_files:
        sample_file = csv_files[0]
        print(f"\nSample file: {sample_file.name}")
        df = pd.read_csv(sample_file)
        print(df.head())
        print(f"\nShape: {df.shape}")
        print(f"Columns: {list(df.columns)}")
        print(f"Date range: {df['date'].min()} to {df['date'].max()}")


def show_stocks():
    print("\n" + "=" * 50)
    print("Available stocks:")
    print("=" * 50)
    csv_files = list(CN_STOCK_DATA.glob("*.csv"))
    csv_files = [f for f in csv_files if not f.name.startswith("index_")]
    for f in csv_files[:10]:
        stock_code = f.stem
        print(f"  {stock_code}")
    if len(csv_files) > 10:
        print(f"  ... and {len(csv_files) - 10} more")


def calculate_simple_return():
    print("\n" + "=" * 50)
    print("Simple analysis: Calculate returns")
    print("=" * 50)

    sample_file = CN_STOCK_DATA / "600519.csv"
    if sample_file.exists():
        df = pd.read_csv(sample_file)
        df["return"] = df["close"].pct_change()
        df["ma20"] = df["close"].rolling(20).mean()
        print("\n贵州茅台 (600519) 数据分析:")
        print(df[["date", "close", "return", "ma20"]].tail(10))
        print(f"\nAverage daily return: {df['return'].mean() * 100:.2f}%")
        print(f"Return std: {df['return'].std() * 100:.2f}%")


if __name__ == "__main__":
    test_data_files()
    show_stocks()
    calculate_simple_return()
