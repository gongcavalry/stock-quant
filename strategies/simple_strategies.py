import pandas as pd
import numpy as np
from qlib.data import D
from qlib.strategy.base import BaseStrategy


class SimpleMomentumStrategy(BaseStrategy):
    def __init__(self, lookback_period=20, top_k=10):
        self.lookback_period = lookback_period
        self.top_k = top_k

    def get_momentum(self, prices):
        returns = prices.pct_change()
        momentum = returns.rolling(self.lookback_period).mean()
        return momentum

    def generate_signals(self, data):
        close_prices = data.xs("$close", level=1, axis=1)
        momentum = self.get_momentum(close_prices)
        latest_momentum = momentum.iloc[-1]
        top_stocks = latest_momentum.nlargest(self.top_k).index.tolist()
        signals = pd.Series(0, index=close_prices.columns)
        signals[top_stocks] = 1.0 / self.top_k
        return signals


class MeanReversionStrategy(BaseStrategy):
    def __init__(self, lookback_period=20, z_threshold=2.0):
        self.lookback_period = lookback_period
        self.z_threshold = z_threshold

    def get_zscore(self, prices):
        returns = prices.pct_change()
        rolling_mean = returns.rolling(self.lookback_period).mean()
        rolling_std = returns.rolling(self.lookback_period).std()
        zscore = (returns - rolling_mean) / rolling_std
        return zscore

    def generate_signals(self, data):
        close_prices = data.xs("$close", level=1, axis=1)
        zscore = self.get_zscore(close_prices)
        latest_zscore = zscore.iloc[-1]
        signals = pd.Series(0, index=close_prices.columns)
        oversold = latest_zscore < -self.z_threshold
        signals[oversold] = 1.0
        overbought = latest_zscore > self.z_threshold
        signals[overbought] = -1.0
        return signals
