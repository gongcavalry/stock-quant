# Qlib A股/港股量化投资平台

基于微软 Qlib 的 A 股和港股量化投资研究平台。

## 项目结构

```
stock/
├── data/                    # 数据存储目录
│   ├── cn_stock/           # A股数据
│   └── hk_stock/           # 港股数据
├── qlib_data/              # Qlib格式数据
│   ├── cn_stocks/          # A股Qlib数据
│   └── hk_stocks/          # 港股Qlib数据
├── scripts/                 # 脚本目录
│   ├── download_cn_stock.py # A股数据下载
│   ├── download_hk_stock.py # 港股数据下载
│   ├── convert_to_qlib.py  # 转换为Qlib格式
│   ├── init_qlib.py        # 初始化qlib
│   ├── quick_start.py      # 快速启动示例
│   └── example_usage.py    # 使用示例
├── qlib_config/            # Qlib配置文件
├── strategies/              # 策略目录
│   └── simple_strategies.py # 简单策略示例
└── notebooks/              # Jupyter notebooks
```

## 快速开始

### 1. 安装依赖
```bash
cd /Users/liling/Documents/编程/opencode/stock
pip install -r requirements.txt
```

### 2. 下载数据
```bash
# 下载A股数据
python scripts/download_cn_stock.py

# 下载港股数据
python scripts/download_hk_stock.py
```

### 3. 转换为Qlib格式
```bash
python scripts/convert_to_qlib.py
```

### 4. 初始化并验证
```bash
python scripts/quick_start.py
```

## 数据源说明

### A股数据
- **efinance**: 东方财富数据接口，免费
- **tushare**: 需注册获取token，部分免费
- **baostock**: 证券宝数据，免费

### 港股数据
- **efinance**: 支持港股行情
- **akshare**: 另一个可选方案

## 策略示例

项目内置两个简单策略：

1. **动量策略 (SimpleMomentumStrategy)**: 追踪动量最强的股票
2. **均值回归策略 (MeanReversionStrategy)**: 在超卖时买入，超买时卖出

```python
from strategies.simple_strategies import SimpleMomentumStrategy

strategy = SimpleMomentumStrategy(lookback_period=20, top_k=10)
signals = strategy.generate_signals(data)
```

## Qlib 官方资源

- 文档: https://qlib.readthedocs.io
- GitHub: https://github.com/microsoft/qlib
- 论文: https://arxiv.org/abs/2009.11189

## 注意事项

1. 下载全部A股股票数据可能需要较长时间
2. 港股数据接口可能有频率限制
3. 转换数据格式前请确保已下载完整数据