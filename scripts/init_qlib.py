import os
import qlib
from qlib.config import REG_CN
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).parent.parent
DATA_DIR = PROJECT_DIR / "data"
CN_STOCK_DATA = DATA_DIR / "cn_stock"
HK_STOCK_DATA = DATA_DIR / "hk_stock"


def init_cn_stock():
    print("Initializing A-share market...")
    if not CN_STOCK_DATA.exists():
        print(
            f"Data directory {CN_STOCK_DATA} does not exist. Please download data first."
        )
        return False
    provider_config = {
        "class": "LocalProvider",
        "module_path": "qlib.data.data",
        "kwargs": {
            "region": "cn",
            "remote": False,
        },
    }
    qlib.init(provider=provider_config, region=REG_CN)
    print("A-share market initialized successfully.")
    return True


def init_hk_stock():
    print("Initializing HK stock market...")
    if not HK_STOCK_DATA.exists():
        print(
            f"Data directory {HK_STOCK_DATA} does not exist. Please download data first."
        )
        return False
    provider_config = {
        "class": "LocalProvider",
        "module_path": "qlib.data.data",
        "kwargs": {
            "region": "hk",
            "remote": False,
        },
    }
    qlib.init(provider=provider_config, region="hk")
    print("HK stock market initialized successfully.")
    return True


def main():
    print("Initializing Qlib...")
    init_cn_stock()


if __name__ == "__main__":
    main()
