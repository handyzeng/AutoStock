# AutoStock - 股价预测系统

基于MiroFish群体智能思想的多Agent股价预测系统

## 设计思想

本系统借鉴MiroFish的群体智能(Swarm Intelligence)设计理念：

1. **多Agent模拟** - 创建多样化背景的虚拟分析师，每个Agent有不同的投资风格和专长
2. **记忆系统** - 模拟真实分析师的记忆，包含长期记忆（历史分析）和短期记忆（当前市场信息）
3. **群体讨论** - 多轮讨论机制，Agent之间互相辩论、修正观点
4. **观点聚合** - 通过加权投票机制聚合所有Agent的预测

## 系统架构

```
AutoStock/
├── backend/                 # Python后端
│   ├── agents/             # Agent实现
│   │   ├── base.py         # Agent基类
│   │   ├── roles.py        # 角色定义
│   │   ├── registry.py     # Agent注册
│   │   └── llm_client.py   # LLM客户端
│   ├── memory/             # 记忆系统
│   │   ├── short_term.py   # 短期记忆
│   │   ├── long_term.py    # 长期记忆
│   │   └── manager.py     # 记忆管理器
│   ├── swarm/              # 群体智能
│   │   ├── debate.py       # 辩论机制
│   │   ├── aggregation.py  # 观点聚合
│   │   └── coordinator.py  # 协调器
│   ├── data/               # 数据获取
│   │   └── fetcher.py      # 股票数据
│   ├── api/                # API接口
│   │   └── main.py
│   └── main.py             # 入口文件
├── frontend/               # Vue前端
│   ├── src/
│   │   ├── main.js
│   │   └── App.vue
│   ├── package.json
│   └── vite.config.js
└── config/                 # 配置文件
    └── settings.py
```

## 快速开始

### 后端设置

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入API密钥
python main.py
```

### 前端设置

```bash
cd frontend
npm install
npm run dev
```

## 配置说明

在 `backend/.env` 中配置：

```env
# LLM API配置
OPENAI_API_KEY=your-api-key-here
OPENAI_API_BASE=https://api.openai.com/v1
MODEL_NAME=gpt-4

# 股票数据API (可选)
TUSHARE_TOKEN=your-tushare-token

# 服务配置
HOST=0.0.0.0
PORT=8000
DEBUG=true
```

## API接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/` | GET | 健康检查 |
| `/health` | GET | 服务状态 |
| `/predict` | POST | 发起股价预测 |
| `/stock/{symbol}` | GET | 获取股票数据 |
| `/agents` | GET | 获取Agent列表 |

### 预测请求示例

```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "600519",
    "use_llm": true,
    "agent_count": 8,
    "debate_rounds": 3
  }'
```

## Agent角色类型

系统内置8种不同背景的虚拟分析师：

| 角色 | 专长 | 投资风格 |
|------|------|----------|
| 技术分析师 | K线形态、均线系统、MACD、KDJ | 趋势交易 |
| 基本面分析师 | 财务分析、DCF估值、行业研究 | 价值投资 |
| 宏观分析师 | 货币政策、财政政策、经济周期 | 宏观配置 |
| 趋势交易者 | 动量指标、趋势信号、止损策略 | 趋势跟踪 |
| 价值投资者 | 股息分析、估值模型、安全边际 | 长期价值 |
| 短线交易员 | 盘口分析、资金流向、龙虎榜 | 超短线 |
| 情绪分析师 | 情绪指标、舆情分析、投资者行为 | 逆向投资 |
| 行业专家 | 行业周期、竞争格局、产业链 | 行业轮动 |

## 预测流程

1. **数据获取** - 获取股票实时数据、历史K线、相关新闻
2. **初始分析** - 每个Agent独立分析并给出预测
3. **群体讨论** - 多轮辩论，Agent互相交流观点
4. **观点聚合** - 加权投票得出最终预测结果

## 技术栈

- **后端**: FastAPI, Pydantic, OpenAI SDK
- **前端**: Vue 3, Element Plus, Chart.js
- **数据**: 支持Tushare API（可选）

## License

MIT License
