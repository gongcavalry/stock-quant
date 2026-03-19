"""
Qlib 研究教程 - 基础篇

本教程介绍如何使用 Qlib 进行量化研究：
1. 数据加载
2. 因子构建
3. 模型训练
4. 策略回测
"""

import qlib
from qlib.config import REG_CN
from qlib.data import D
from qlib.data.dataset import DatasetH
from qlib.data.data import LocalProvider
from qlib.utils import init_instance_by_config
import pandas as pd
from pathlib import Path

PROJECT_DIR = Path(__file__).parent.parent
QLIB_DATA_DIR = PROJECT_DIR / "qlib_data" / "cn_stocks"

print("=" * 60)
print("Qlib 研究教程")
print("=" * 60)

# ========================================
# 第一步：初始化 Qlib
# ========================================
print("\n【第一步】初始化 Qlib")


def init_qlib_with_local_data():
    """使用本地数据初始化 Qlib"""
    provider_config = {
        "class": "LocalProvider",
        "module_path": "qlib.data.data",
        "kwargs": {
            "region": REG_CN,
            "remote": False,
        },
    }

    # 方案1：使用 qlib 内置数据（需要先下载）
    # qlib.init(provider=provider_config, region=REG_CN)

    # 方案2：使用我们自己的数据（推荐新手）
    # 先用 pandas 直接分析数据
    print("使用本地 CSV 数据进行分析...")
    return True


init_qlib_with_local_data()

# ========================================
# 第二步：加载数据
# ========================================
print("\n【第二步】加载股票数据")


def load_stock_data(stock_code="600519"):
    """加载单只股票数据"""
    data_file = PROJECT_DIR / "data" / "cn_stock" / f"{stock_code}.csv"

    if not data_file.exists():
        print(f"数据文件不存在: {data_file}")
        print("请先运行: python scripts/download_cn_stock.py")
        return None

    df = pd.read_csv(data_file)
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date")

    print(f"\n股票 {stock_code} 数据:")
    print(df.head())
    print(f"\n数据形状: {df.shape}")
    print(f"日期范围: {df.index.min()} ~ {df.index.max()}")

    return df


df = load_stock_data("600519")

# ========================================
# 第三步：构建因子
# ========================================
print("\n【第三步】构建技术因子")


def build_factors(df):
    """构建常用技术因子"""
    if df is None:
        return None

    # 价格因子
    df["return_1d"] = df["close"].pct_change(1)  # 日收益率
    df["return_5d"] = df["close"].pct_change(5)  # 5日收益率
    df["return_20d"] = df["close"].pct_change(20)  # 20日收益率

    # 均线因子
    df["ma5"] = df["close"].rolling(5).mean()  # 5日均线
    df["ma10"] = df["close"].rolling(10).mean()  # 10日均线
    df["ma20"] = df["close"].rolling(20).mean()  # 20日均线
    df["ma60"] = df["close"].rolling(60).mean()  # 60日均线

    # 均线偏离
    df["ma5_bias"] = (df["close"] - df["ma5"]) / df["ma5"]  # 5日均线偏离
    df["ma20_bias"] = (df["close"] - df["ma20"]) / df["ma20"]  # 20日均线偏离

    # 波动率因子
    df["volatility_20"] = df["return_1d"].rolling(20).std()  # 20日波动率

    # 成交量因子
    df["volume_ma5"] = df["volume"].rolling(5).mean()  # 5日均量
    df["volume_ratio"] = df["volume"] / df["volume_ma5"]  # 量比

    # 动量因子
    df["momentum_10"] = df["close"] / df["close"].shift(10) - 1  # 10日动量
    df["momentum_20"] = df["close"] / df["close"].shift(20) - 1  # 20日动量

    # RSI
    delta = df["close"].diff()
    gain = (delta.where(delta > 0, 0)).rolling(14).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
    rs = gain / loss
    df["rsi_14"] = 100 - (100 / (1 + rs))

    # MACD
    df["ema12"] = df["close"].ewm(span=12).mean()
    df["ema26"] = df["close"].ewm(span=26).mean()
    df["macd"] = df["ema12"] - df["ema26"]
    df["macd_signal"] = df["macd"].ewm(span=9).mean()
    df["macd_hist"] = df["macd"] - df["macd_signal"]

    # 布林带
    df["boll_mid"] = df["close"].rolling(20).mean()
    df["boll_std"] = df["close"].rolling(20).std()
    df["boll_upper"] = df["boll_mid"] + 2 * df["boll_std"]
    df["boll_lower"] = df["boll_mid"] - 2 * df["boll_std"]
    df["boll_width"] = (df["boll_upper"] - df["boll_lower"]) / df["boll_mid"]

    print("\n因子构建完成，新增列:")
    factor_cols = [
        "return_1d",
        "return_5d",
        "ma5",
        "ma20",
        "volatility_20",
        "rsi_14",
        "macd",
        "boll_upper",
        "boll_lower",
    ]
    print(df[factor_cols].tail(10))

    return df


df = build_factors(df)

# ========================================
# 第四步：构建标签
# ========================================
print("\n【第四步】构建预测标签")


def build_labels(df, forward_period=5):
    """构建预测标签"""
    if df is None:
        return None

    # 未来N日收益率
    df["label_return"] = df["close"].shift(-forward_period) / df["close"] - 1

    # 未来N日涨跌方向 (分类问题)
    df["label_direction"] = (df["label_return"] > 0).astype(int)

    # 未来N日是否涨幅超过5% (极端收益)
    df["label_high_return"] = (df["label_return"] > 0.05).astype(int)

    print(f"\n标签统计 (预测 {forward_period} 日后):")
    print(f"平均收益率: {df['label_return'].mean() * 100:.2f}%")
    print(f"上涨概率: {df['label_direction'].mean() * 100:.2f}%")
    print(f"涨幅>5%概率: {df['label_high_return'].mean() * 100:.2f}%")

    return df


df = build_labels(df, forward_period=5)

# ========================================
# 第五步：数据准备
# ========================================
print("\n【第五步】准备训练数据")


def prepare_ml_data(df):
    """准备机器学习数据"""
    if df is None:
        return None

    # 特征列
    feature_cols = [
        "return_1d",
        "return_5d",
        "return_20d",
        "ma5_bias",
        "ma20_bias",
        "volatility_20",
        "volume_ratio",
        "momentum_10",
        "momentum_20",
        "rsi_14",
        "macd",
        "macd_hist",
        "boll_width",
    ]

    # 标签列
    label_col = "label_return"

    # 删除NaN
    df_clean = df[feature_cols + [label_col]].dropna()

    print(f"\n有效数据条数: {len(df_clean)}")
    print(f"特征数量: {len(feature_cols)}")
    print(f"\n特征列表:")
    for i, col in enumerate(feature_cols, 1):
        print(f"  {i}. {col}")

    return df_clean, feature_cols, label_col


ml_data = prepare_ml_data(df)
if ml_data:
    df_clean, feature_cols, label_col = ml_data

# ========================================
# 第六步：模型训练示例
# ========================================
print("\n【第六步】机器学习模型示例")


def train_simple_model(df_clean, feature_cols, label_col):
    """训练简单的预测模型"""
    from sklearn.model_selection import train_test_split
    from sklearn.ensemble import RandomForestRegressor
    from sklearn.metrics import mean_squared_error, r2_score
    import numpy as np

    # 划分训练测试集（按时间）
    train_size = int(len(df_clean) * 0.8)
    train_df = df_clean.iloc[:train_size]
    test_df = df_clean.iloc[train_size:]

    X_train = train_df[feature_cols]
    y_train = train_df[label_col]
    X_test = test_df[feature_cols]
    y_test = test_df[label_col]

    print(f"\n训练集: {len(X_train)} 条")
    print(f"测试集: {len(X_test)} 条")

    # 训练随机森林
    model = RandomForestRegressor(n_estimators=100, max_depth=5, random_state=42)
    model.fit(X_train, y_train)

    # 预测
    y_pred = model.predict(X_test)

    # 评估
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"\n模型性能:")
    print(f"  MSE: {mse:.6f}")
    print(f"  R²: {r2:.4f}")

    # 特征重要性
    importance = pd.DataFrame(
        {"feature": feature_cols, "importance": model.feature_importances_}
    ).sort_values("importance", ascending=False)

    print(f"\n特征重要性 Top 5:")
    print(importance.head().to_string(index=False))

    return model, importance


if ml_data:
    model, importance = train_simple_model(df_clean, feature_cols, label_col)

# ========================================
# 第七步：策略回测框架
# ========================================
print("\n【第七步】策略回测框架")


def simple_backtest(df, signal_col="momentum_20", threshold=0.05):
    """简单的策略回测"""
    if df is None:
        return None

    # 生成信号
    df["signal"] = 0
    df.loc[df[signal_col] > threshold, "signal"] = 1  # 买入信号
    df.loc[df[signal_col] < -threshold, "signal"] = -1  # 卖出信号

    # 计算策略收益
    df["strategy_return"] = df["signal"].shift(1) * df["return_1d"]
    df["cumulative_return"] = (1 + df["return_1d"]).cumprod()
    df["cumulative_strategy"] = (1 + df["strategy_return"].fillna(0)).cumprod()

    # 统计
    total_days = len(df)
    buy_days = (df["signal"] == 1).sum()
    sell_days = (df["signal"] == -1).sum()

    buy_hold_return = df["cumulative_return"].iloc[-1] - 1
    strategy_return = df["cumulative_strategy"].iloc[-1] - 1

    print(f"\n策略: {signal_col} > {threshold} 买入, < -{threshold} 卖出")
    print(f"总交易日: {total_days}")
    print(f"买入信号日: {buy_days} ({buy_days / total_days * 100:.1f}%)")
    print(f"卖出信号日: {sell_days} ({sell_days / total_days * 100:.1f}%)")
    print(f"\n买入持有收益: {buy_hold_return * 100:.2f}%")
    print(f"策略收益: {strategy_return * 100:.2f}%")

    return df


backtest_df = simple_backtest(df.copy())

print("\n" + "=" * 60)
print("教程完成！")
print("=" * 60)
print("\n下一步建议:")
print("  1. 研究 notebooks/ml_strategy.ipynb - 机器学习策略")
print("  2. 研究 notebooks/backtest.ipynb - 完整回测框架")
print("  3. 运行 python scripts/download_cn_stock.py 下载更多股票")
