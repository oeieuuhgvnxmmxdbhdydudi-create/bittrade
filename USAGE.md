# BitTrade 使用指南

## 快速开始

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

#### 方式一：使用启动脚本（推荐）

**启动后端：**
```bash
start_backend.bat
```

**启动前端：**
```bash
start_frontend.bat
```

#### 方式二：手动启动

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

## 使用流程

### 第一步：更新股票列表

1. 打开系统，进入"股票列表"页面
2. 点击"更新股票列表"按钮
3. 等待数据下载完成（首次使用需要一些时间）

### 第二步：查看K线图

1. 在股票列表中选择感兴趣的股票
2. 点击"查看K线"按钮
3. 系统会自动下载K线数据并展示专业的蜡烛图

### 第三步：配置策略

1. 进入"策略配置"页面
2. 点击"新建策略"
3. 选择策略类型（如：双均线策略）
4. 配置策略参数
5. 保存策略

### 第四步：运行回测

1. 在股票列表中选择股票
2. 点击"回测"按钮
3. 选择策略和回测时间范围
4. 点击"开始回测"
5. 查看回测结果

### 第五步：分析结果

1. 进入"回测结果"页面
2. 查看所有回测记录
3. 点击某条记录查看详细信息：
   - 绩效指标（收益率、夏普比率、最大回撤等）
   - 资产曲线图
   - 详细交易记录

## 数据源配置

### AKShare（默认启用）
无需配置，开箱即用。

### Tushare（可选）
1. 注册Tushare账号：https://tushare.pro/register
2. 获取Token
3. 在 `backend/app/config.py` 中设置：
```python
TUSHARE_TOKEN = "your_token_here"
```

或设置环境变量：
```bash
set TUSHARE_TOKEN=your_token_here
```

## 内置策略说明

### 双均线策略（MA Cross）
- **原理**：短期均线上穿长期均线时买入，下穿时卖出
- **参数**：
  - `short_period`: 短期均线周期（默认5）
  - `long_period`: 长期均线周期（默认20）

## 自定义策略开发

可以参考 `backend/app/strategies/ma_cross.py` 创建自己的策略。

基本步骤：
1. 继承 `StrategyBase` 类
2. 实现 `on_data()` 方法（策略逻辑）
3. 实现 `get_params_schema()` 方法（参数定义）
4. 在 `backend/app/strategies/__init__.py` 中注册策略

## 常见问题

### Q: 更新股票列表失败？
A: 检查网络连接，确保可以访问数据源API。

### Q: K线数据加载慢？
A: 首次下载数据需要时间，后续会从本地数据库读取，速度会很快。

### Q: 回测结果不准确？
A: 回测结果仅供参考，实际交易会受到更多因素影响（滑点、手续费、流动性等）。

### Q: 如何添加更多策略？
A: 参考"自定义策略开发"章节，或等待后续版本更新。

## 技术支持

如有问题，请查看：
- API文档：http://localhost:8000/docs
- 项目README：README.md
- 实施计划：implementation_plan.md

## 注意事项

⚠️ **重要提示**：
- 本系统仅用于学习和研究，不构成投资建议
- 回测结果不代表未来收益
- 投资有风险，入市需谨慎
