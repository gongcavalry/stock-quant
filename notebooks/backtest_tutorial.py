"""
Qlib 进阶教程 - 回测篇

使用 Qlib 内置的回测框架进行策略回测
"""

import pandas as pd
import numpy as np
from pathlib import Path

PROJECT_DIR = Path(__file__).parent.parent
DATA_DIR = PROJECT_DIR / "data" / "cn_stock"

print("=" * 60)
print("Qlib 进阶教程 - 回测篇")
print("=" * 60)

# ========================================
# 第一步：加载数据
# ========================================
print("\n【第一步】加载多只股票数据")


def load_multiple_stocks(stock_codes):
    """加载多只股票数据"""
    data = {}
    for code in stock_codes:
        file_path = DATA_DIR / f"{code}.csv"
        if file_path.exists():
            df = pd.read_csv(file_path)
            df["date"] = pd.to_datetime(df["date"])
            df = df.set_index("date")
            data[code] = df
            print(f"  加载 {code}: {len(df)} 条记录")
    return data


stock_codes = ["600519", "000001", "600036", "000333", "002415"]
data = load_multiple_stocks(stock_codes)

# ========================================
# 第二步：构建因子
# ========================================
print("\n【第二步】构建因子矩阵")


def build_factor_matrix(data):
    """构建因子矩阵"""
    factors = {}

    for code, df in data.items():
        # 动量因子
        df["momentum_5"] = df["close"].pct_change(5)
        df["momentum_10"] = df["close"].pct_change(10)
        df["momentum_20"] = df["close"].pct_change(20)

        # 反转因子
        df["reversal_5"] = -df["close"].pct_change(5)

        # 波动率因子
        df["volatility"] = df["close"].pct_change().rolling(20).std()

        # 均线偏离
        df["ma_bias"] = (df["close"] - df["close"].rolling(20).mean()) / df[
            "close"
        ].rolling(20).mean()

        # 成交量因子
        df["volume_ma"] = df["volume"].rolling(5).mean()
        df["volume_ratio"] = df["volume"] / df["volume_ma"]

        # RSI
        delta = df["close"].diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss.replace(0, np.nan)
        df["rsi"] = 100 - (100 / (1 + rs))

        data[code] = df

        # 保存因子
        factors[code] = df[
            [
                "momentum_5",
                "momentum_10",
                "momentum_20",
                "volatility",
                "ma_bias",
                "volume_ratio",
                "rsi",
            ]
        ]

    return factors


factors = build_factor_matrix(data)

# ========================================
# 第三步：构建策略
# ========================================
print("\n【第三步】构建交易策略")


class Strategy:
    """策略基类"""

    def __init__(self, name):
        self.name = name
        self.positions = {}
        self.trades = []

    def generate_signals(self, data):
        raise NotImplementedError

    def backtest(self, data, initial_capital=100000):
        """回测"""
        signals = self.generate_signals(data)
        return self._run_backtest(data, signals, initial_capital)

    def _run_backtest(self, data, signals, initial_capital):
        """执行回测"""
        capital = initial_capital
        cash = initial_capital
        positions = {}
        portfolio_value = []
        dates = signals.index

        for date in dates:
            # 更新持仓价值
            total_value = cash
            for code, shares in positions.items():
                if code in data and date in data[code].index:
                    price = data[code].loc[date, "close"]
                    total_value += shares * price

            portfolio_value.append({"date": date, "value": total_value})

            # 执行信号
            signal = signals.loc[date]
            for code, action in signal.items():
                if code not in data:
                    continue
                price = data[code].loc[date, "close"]

                if action == 1 and code not in positions:  # 买入
                    shares = int(cash * 0.2 / price)  # 仓位控制在20%
                    if shares > 0:
                        positions[code] = shares
                        cash -= shares * price
                        self.trades.append(
                            {
                                "date": date,
                                "code": code,
                                "action": "buy",
                                "price": price,
                                "shares": shares,
                            }
                        )

                elif action == -1 and code in positions:  # 卖出
                    shares = positions.pop(code)
                    cash += shares * price
                    self.trades.append(
                        {
                            "date": date,
                            "code": code,
                            "action": "sell",
                            "price": price,
                            "shares": shares,
                        }
                    )

        # 最终净值
        final_value = cash
        for code, shares in positions.items():
            if code in data:
                last_date = data[code].index[-1]
                price = data[code].loc[last_date, "close"]
                final_value += shares * price

        return {
            "initial_capital": initial_capital,
            "final_value": final_value,
            "total_return": (final_value - initial_capital) / initial_capital,
            "trades": len(self.trades),
            "portfolio_value": pd.DataFrame(portfolio_value),
        }


class MomentumStrategy(Strategy):
    """动量策略"""

    def __init__(self, lookback=20, top_n=3):
        super().__init__("动量策略")
        self.lookback = lookback
        self.top_n = top_n

    def generate_signals(self, data):
        """生成信号"""
        all_dates = sorted(set().union(*[set(df.index) for df in data.values()]))

        signals_list = []
        for date in all_dates:
            signal = {}
            returns = {}

            for code, df in data.items():
                if date in df.index:
                    idx = df.index.get_loc(date)
                    if idx >= self.lookback:
                        ret = (
                            df.iloc[idx]["close"]
                            / df.iloc[idx - self.lookback]["close"]
                        ) - 1
                        returns[code] = ret

            # 选择动量最强的 top_n 只股票
            if returns:
                sorted_returns = sorted(
                    returns.items(), key=lambda x: x[1], reverse=True
                )
                top_stocks = [code for code, _ in sorted_returns[: self.top_n]]

                for code in data.keys():
                    if code in top_stocks:
                        signal[code] = 1  # 买入
                    elif code in returns:
                        signal[code] = 0  # 持有/中性

            signals_list.append({"date": date, "signal": signal})

        signals_df = pd.DataFrame(signals_list)
        signals_df = signals_df.set_index("date")
        return signals_df


class RSIStrategy(Strategy):
    """RSI策略"""

    def __init__(self, oversold=30, overbought=70):
        super().__init__("RSI策略")
        self.oversold = oversold
        self.overbought = overbought

    def generate_signals(self, data):
        """生成信号"""
        all_dates = sorted(set().union(*[set(df.index) for df in data.values()]))

        signals_list = []
        for date in all_dates:
            signal = {}

            for code, df in data.items():
                if date in df.index and "rsi" in df.columns:
                    rsi = df.loc[date, "rsi"]
                    if pd.notna(rsi):
                        if rsi < self.oversold:
                            signal[code] = 1  # 超卖，买入
                        elif rsi > self.overbought:
                            signal[code] = -1  # 超买，卖出
                        else:
                            signal[code] = 0  # 中性

            signals_list.append({"date": date, "signal": signal})

        signals_df = pd.DataFrame(signals_list)
        signals_df = signals_df.set_index("date")
        return signals_df


# ========================================
# 第四步：运行回测
# ========================================
print("\n【第四步】运行策略回测")

# 动量策略
momentum_strategy = MomentumStrategy(lookback=20, top_n=3)
momentum_result = momentum_strategy.backtest(data, initial_capital=100000)

print(f"\n动量策略回测结果:")
print(f"  初始资金: {momentum_result['initial_capital']:,.0f}")
print(f"  最终资金: {momentum_result['final_value']:,.0f}")
print(f"  总收益率: {momentum_result['total_return'] * 100:.2f}%")
print(f"  交易次数: {momentum_result['trades']}")

# RSI策略
rsi_strategy = RSIStrategy(oversold=30, overbought=70)
rsi_result = rsi_strategy.backtest(data, initial_capital=100000)

print(f"\nRSI策略回测结果:")
print(f"  初始资金: {rsi_result['initial_capital']:,.0f}")
print(f"  最终资金: {rsi_result['final_value']:,.0f}")
print(f"  总收益率: {rsi_result['total_return'] * 100:.2f}%")
print(f"  交易次数: {rsi_result['trades']}")

# ========================================
# 第五步：绩效分析
# ========================================
print("\n【第五步】绩效分析")


def analyze_performance(portfolio_value, benchmark_data=None):
    """分析绩效"""
    df = portfolio_value.set_index("date")
    df["return"] = df["value"].pct_change()

    # 年化收益
    total_days = (df.index[-1] - df.index[0]).days
    annual_return = (df["value"].iloc[-1] / df["value"].iloc[0]) ** (
        365 / total_days
    ) - 1

    # 年化波动率
    annual_volatility = df["return"].std() * np.sqrt(252)

    # 夏普比率（假设无风险利率 3%）
    sharpe_ratio = (
        (annual_return - 0.03) / annual_volatility if annual_volatility > 0 else 0
    )

    # 最大回撤
    df["cummax"] = df["value"].cummax()
    df["drawdown"] = (df["value"] - df["cummax"]) / df["cummax"]
    max_drawdown = df["drawdown"].min()

    return {
        "annual_return": annual_return,
        "annual_volatility": annual_volatility,
        "sharpe_ratio": sharpe_ratio,
        "max_drawdown": max_drawdown,
    }


momentum_perf = analyze_performance(momentum_result["portfolio_value"])
print(f"\n动量策略绩效:")
print(f"  年化收益: {momentum_perf['annual_return'] * 100:.2f}%")
print(f"  年化波动: {momentum_perf['annual_volatility'] * 100:.2f}%")
print(f"  夏普比率: {momentum_perf['sharpe_ratio']:.2f}")
print(f"  最大回撤: {momentum_perf['max_drawdown'] * 100:.2f}%")

rsi_perf = analyze_performance(rsi_result["portfolio_value"])
print(f"\nRSI策略绩效:")
print(f"  年化收益: {rsi_perf['annual_return'] * 100:.2f}%")
print(f"  年化波动: {rsi_perf['annual_volatility'] * 100:.2f}%")
print(f"  夏普比率: {rsi_perf['sharpe_ratio']:.2f}")
print(f"  最大回撤: {rsi_perf['max_drawdown'] * 100:.2f}%")

print("\n" + "=" * 60)
print("教程完成！")
print("=" * 60)
print("\n下一步:")
print("  1. 尝试不同的策略参数")
print("  2. 添加更多股票进行回测")
print("  3. 研究 notebooks/ml_strategy.ipynb - 机器学习策略")
