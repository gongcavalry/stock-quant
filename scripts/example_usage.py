import qlib
from qlib.config import REG_CN
from qlib.utils import init_instance_by_config
from qlib.workflow import R
from qlib.workflow.record_temp import SignalRecord, PortAnaRecord
from qlib.data import D
from qlib.data.dataset import DatasetH, DataHandlerLP
from qlib.data.data import LocalProvider
import pandas as pd
from datetime import datetime

PROJECT_DIR = "/Users/liling/Documents/编程/opencode/stock"
QLIB_DATA_DIR = f"{PROJECT_DIR}/qlib_data"


def init_qlib_cn():
    provider_config = {
        "class": "LocalProvider",
        "module_path": "qlib.data.data",
        "kwargs": {
            "region": REG_CN,
            "remote": False,
        },
    }
    qlib.init(provider=provider_config, region=REG_CN)


def load_custom_data():
    cn_stocks_path = f"{QLIB_DATA_DIR}/cn_stocks"
    handler_config = {
        "class": "DataHandlerLP",
        "module_path": "qlib.data.dataset",
        "kwargs": {
            "instruments": "all",
            "start_time": "2020-01-01",
            "end_time": datetime.now().strftime("%Y-%m-%d"),
            "feature": ["$open", "$close", "$high", "$low", "$volume"],
        },
    }
    handler = init_instance_by_config(handler_config)
    return handler


def simple_backtest():
    dataset_config = {
        "class": "DatasetH",
        "module_path": "qlib.data.dataset",
        "kwargs": {
            "handler": {
                "class": "Alpha158",
                "module_path": "qlib.contrib.data.handler",
            },
            "segments": {
                "train": ("2018-01-01", "2020-12-31"),
                "valid": ("2021-01-01", "2021-12-31"),
                "test": ("2022-01-01", "2023-12-31"),
            },
        },
    }
    dataset = init_instance_by_config(dataset_config)
    print("Dataset created successfully.")
    return dataset


def run_strategy_example():
    calbacktest_config = {
        "class": "Strategy",
        "module_path": "qlib.strategy",
        "kwargs": {
            "signal": {
                "class": "Signal",
                "module_path": "qlib.strategy.signal",
            },
            "topk": 50,
            "n_drop": 5,
        },
    }
    portfolio_config = {
        "class": "Portfolio",
        "module_path": "qlib.portfolio",
        "kwargs": {
            "cash": 1000000,
        },
    }
    executor_config = {
        "class": "SimulatorExecutor",
        "module_path": "qlib.backtest.executor",
        "kwargs": {
            "time_per_step": "day",
            "generate_portfolio_metrics": True,
        },
    }
    backtest_config = {
        "class": "Backtest",
        "module_path": "qlib.backtest",
        "kwargs": {
            "strategy": calbacktest_config,
            "portfolio": portfolio_config,
            "executor": executor_config,
        },
    }


def main():
    print("Qlib CN Stock Example")
    print("=" * 50)
    init_qlib_cn()
    print("Qlib initialized with CN stock data.")
    handler = load_custom_data()
    print("Custom data handler created.")
    dataset = simple_backtest()
    print("Backtest dataset ready.")


if __name__ == "__main__":
    main()
