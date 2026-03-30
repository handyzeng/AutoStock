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
│   │   └── registry.py     # Agent注册
│   ├── memory/             # 记忆系统
│   │   ├── short_term.py   # 短期记忆
│   │   └── long_term.py    # 长期记忆
│   ├── swarm/              # 群体智能
│   │   ├── debate.py       # 辩论机制
│   │   ├── aggregation.py  # 观点聚合
│   │   └── coordinator.py  # 协调器
│   ├── data/               # 数据获取
│   │   └── fetcher.py      # 股票数据
│   └── api/                # API接口
├── frontend/               # Vue前端
└── config/                 # 配置文件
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

## Agent角色类型

- **技术分析师** - 专注K线、均线、成交量等技术指标
- **基本面分析师** - 关注财务数据、行业趋势
- **宏观分析师** - 关注宏观经济、政策影响
- **趋势交易者** - 关注短期动量、趋势信号
- **价值投资者** - 关注估值、股息、长期价值
- **短线交易员** - 关注盘口、资金流向
