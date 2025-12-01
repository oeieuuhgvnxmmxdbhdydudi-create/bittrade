# BitTrade - A股量化交易回测系统

一个类似同花顺的A股量化交易回测系统，支持多数据源、历史数据回测、经典策略库和自定义策略开发。

## ✨ 功能特性

- 📊 **多数据源集成**：支持Tushare、AKShare等免费API，自动切换可用数据源
- 📈 **专业K线图**：基于ECharts的专业级K线图，支持缩放、拖拽、技术指标叠加
- 🎯 **经典策略库**：内置双均线、MACD、布林带等经典策略
- 🔧 **自定义策略**：支持用户编写Python代码实现自己的策略
- 🚀 **高性能回测**：事件驱动的回测引擎，支持滑点和手续费模拟
- 📉 **绩效分析**：计算收益率、夏普比率、最大回撤、胜率等专业指标
- 💻 **现代化界面**：Vue 3 + Element Plus，类似同花顺的专业交易界面

## 🛠️ 技术栈

### 后端
- **框架**: Python 3.9+, FastAPI
- **数据库**: SQLite（轻量级，无需额外配置）
- **数据源**: Tushare, AKShare
- **数据处理**: Pandas, NumPy

### 前端
- **框架**: Vue 3, Vite
- **UI组件**: Element Plus
- **图表**: ECharts 5
- **路由**: Vue Router 4

## 📦 项目结构

```
bittrade/
├── backend/                      # 后端服务
│   ├── app/
│   │   ├── api/                 # API路由
│   │   ├── core/                # 核心业务逻辑
│   │   ├── datasources/         # 数据源适配器
│   │   ├── models/              # 数据模型
│   │   ├── strategies/          # 策略库
│   │   ├── config.py            # 配置文件
│   │   ├── database.py          # 数据库连接
│   │   └── main.py              # FastAPI入口
│   └── requirements.txt         # Python依赖
├── frontend/                     # 前端界面
│   ├── src/
│   │   ├── views/               # 页面组件
│   │   ├── utils/               # 工具函数
│   │   ├── router/              # 路由配置
│   │   └── App.vue              # 根组件
│   └── package.json             # Node依赖
├── data/                        # 数据存储目录
├── start_backend.bat            # 后端启动脚本
├── start_frontend.bat           # 前端启动脚本
└── USAGE.md                     # 详细使用指南
```

## 🚀 快速开始

### 1. 安装依赖

#### 后端依赖
```bash
cd backend
pip install -r requirements.txt
```

#### 前端依赖
```bash
cd frontend
npm install
```

### 2. 启动服务

#### Windows用户（推荐）

**启动后端：**
```bash
start_backend.bat
```

**启动前端：**
```bash
start_frontend.bat
```

#### 手动启动

**启动后端：**
```bash
cd backend
python -m uvicorn app.main:app --reload
```

**启动前端：**
```bash
cd frontend
npm run dev
```

### 3. 访问系统

- **前端界面**: http://localhost:5173
- **后端API**: http://localhost:8000
- **API文档**: http://localhost:8000/docs

## 📖 使用指南

详细使用说明请查看 [USAGE.md](USAGE.md)

### 基本流程

1. **更新股票列表** - 从数据源下载A股股票列表
2. **查看K线图** - 选择股票查看专业K线图
3. **配置策略** - 创建和管理交易策略
4. **运行回测** - 在历史数据上测试策略
5. **分析结果** - 查看绩效指标和交易记录

## 📊 内置策略

### 双均线策略（MA Cross）
- 短期均线上穿长期均线时买入
- 短期均线下穿长期均线时卖出
- 可配置参数：短期周期、长期周期

### MACD策略
- DIF上穿DEA（金叉）时买入
- DIF下穿DEA（死叉）时卖出
- 可配置参数：快速周期、慢速周期、信号周期

### 布林带策略（Bollinger Bands）
- 价格跌破下轨时买入（超卖）
- 价格突破上轨时卖出（超买）
- 可配置参数：均线周期、标准差倍数

### RSI策略
- RSI低于超卖阈值时买入
- RSI高于超买阈值时卖出
- 可配置参数：RSI周期、超买阈值、超卖阈值

## 🔧 配置说明

### 数据源配置

**AKShare（默认）**：无需配置，开箱即用

**Tushare（可选）**：
1. 注册账号：https://tushare.pro/register
2. 获取Token
3. 在 `backend/app/config.py` 中设置 `TUSHARE_TOKEN`

### 回测参数配置

在 `backend/app/config.py` 中可以调整：
- `DEFAULT_INITIAL_CAPITAL`: 默认初始资金（10万）
- `DEFAULT_COMMISSION`: 默认手续费率（0.03%）
- `DEFAULT_SLIPPAGE`: 默认滑点率（0.1%）

## 🎯 功能截图

系统包含以下主要页面：
- 📋 股票列表：搜索、筛选、批量操作
- 📈 K线图表：专业蜡烛图、成交量、技术指标
- ⚙️ 策略配置：创建、编辑、管理策略
- 📊 回测结果：绩效指标、资产曲线、交易记录

## 🔮 开发计划

- [x] 添加更多经典策略（MACD、布林带、RSI）
- [ ] 添加更多经典策略（KDJ）
- [ ] 策略参数优化功能
- [ ] 多策略对比分析
- [ ] 实时数据接口（WebSocket）
- [ ] 策略组合回测
- [ ] 风险管理模块

## ⚠️ 免责声明

本系统仅用于学习和研究目的，不构成任何投资建议。

- 回测结果基于历史数据，不代表未来收益
- 实际交易会受到更多因素影响
- 投资有风险，入市需谨慎

## 📄 License

MIT

## 🤝 贡献

欢迎提交Issue和Pull Request！

## 📧 联系方式

如有问题或建议，请通过以下方式联系：
- 提交Issue
- 查看API文档：http://localhost:8000/docs
