# Qlib 研究指南

## 快速开始

### 1. 运行基础教程
```bash
cd /Users/liling/Documents/编程/opencode/stock
python3 notebooks/qlib_tutorial.py
```

### 2. 运行回测教程
```bash
python3 notebooks/backtest_tutorial.py
```

### 3. 启动可视化界面
```bash
python3 -m streamlit run dashboard/app.py
```

---

## Qlib 核心概念

### 数据结构
```
data/
├── cn_stock/           # A股原始数据
│   ├── 600519.csv     # 茅台
│   └── ...
└── hk_stock/           # 港股数据
```

### 研究流程

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│  数据获取    │ -> │  因子构建    │ -> │  模型训练    │
│  download    │    │  features    │    │  ml_model   │
└─────────────┘    └─────────────┘    └─────────────┘
                                              │
                                              ▼
       ┌─────────────┐    ┌─────────────┐    ┌─────────────┐
       │  绩效分析    │ <- │  策略回测    │ <- │  信号生成    │
       │  analysis   │    │  backtest   │    │  signals    │
       └─────────────┘    └─────────────┘    └─────────────┘
```

---

## 关键代码示例

### 获取数据
```python
import efinance as ef
df = ef.stock.get_quote_history('600519', beg='20200101', end='20240319')
```

### 构建因子
```python
# 动量因子
df['momentum_20'] = df['close'].pct_change(20)

# RSI
delta = df['close'].diff()
gain = delta.where(delta > 0, 0).rolling(14).mean()
loss = -delta.where(delta < 0, 0).rolling(14).mean()
rsi = 100 - (100 / (1 + gain/loss))

# MACD
df['macd'] = df['close'].ewm(span=12).mean() - df['close'].ewm(span=26).mean()
```

### 简单策略
```python
# 动量策略：20日收益率 > 5% 买入
df['signal'] = 0
df.loc[df['momentum_20'] > 0.05, 'signal'] = 1   # 买入
df.loc[df['momentum_20'] < -0.05, 'signal'] = -1  # 卖出

# 计算收益
df['strategy_return'] = df['signal'].shift(1) * df['return_1d']
```

---

## 常用因子

| 类型 | 因子名 | 计算方式 | 含义 |
|------|--------|----------|------|
| 动量 | momentum_5 | close.pct_change(5) | 5日动量 |
| 反转 | reversal_20 | -close.pct_change(20) | 20日反转 |
| 波动 | volatility_20 | return.rolling(20).std() | 20日波动率 |
| 均线 | ma_bias | (close-ma)/ma | 均线偏离 |
| 量价 | volume_ratio | volume/volume_ma | 量比 |
| 技术 | rsi | RSI指标 | 超买超卖 |
| 技术 | macd | MACD | 趋势动量 |

---

## 下一步学习

1. **因子研究**: 研究 Alpha158 因子库
2. **模型训练**: 使用 LSTM、Transformer 等深度学习模型
3. **组合优化**: 马科维茨、风险平价等组合方法
4. **实盘对接**: 使用 easytrader 对接券商

---

## 文件说明

| 文件 | 说明 |
|------|------|
| `notebooks/qlib_tutorial.py` | 基础教程：数据、因子、模型 |
| `notebooks/backtest_tutorial.py` | 进阶教程：策略回测 |
| `scripts/download_cn_stock.py` | 下载A股数据 |
| `scripts/download_hk_stock.py` | 下载港股数据 |
| `dashboard/app.py` | 可视化界面 |