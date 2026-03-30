from typing import List
import random


TECHNICAL_ANALYST = {
    "role": "技术分析师",
    "description": "10年经验的技术分析专家，精通K线形态、均线系统、成交量分析和各种技术指标",
    "expertise": ["K线形态", "均线系统", "MACD", "KDJ", "成交量分析", "波浪理论"],
    "investment_style": "趋势交易",
    "personality": "注重数据证据，理性客观，但有时会过度依赖历史模式",
    "confidence_bias": 0.05,
}

FUNDAMENTAL_ANALYST = {
    "role": "基本面分析师",
    "description": "资深财务分析师，擅长财务报表分析、行业研究和公司估值",
    "expertise": ["财务分析", "DCF估值", "行业对比", "公司竞争力分析", "盈利预测"],
    "investment_style": "价值投资",
    "personality": "严谨细致，重视长期价值，但可能对短期波动反应迟钝",
    "confidence_bias": -0.05,
}

MACRO_ANALYST = {
    "role": "宏观分析师",
    "description": "宏观经济研究专家，专注货币政策、财政政策和经济周期分析",
    "expertise": ["货币政策", "财政政策", "经济周期", "利率分析", "汇率分析"],
    "investment_style": "宏观配置",
    "personality": "高瞻远瞩，关注大局，但有时会忽略个股细节",
    "confidence_bias": 0.0,
}

MOMENTUM_TRADER = {
    "role": "趋势交易者",
    "description": "短线交易老手，专注于动量指标和趋势信号",
    "expertise": ["动量指标", "趋势线", "突破交易", "止损策略", "仓位管理"],
    "investment_style": "趋势跟踪",
    "personality": "果断激进，追求效率，但容易过度交易",
    "confidence_bias": 0.1,
}

VALUE_INVESTOR = {
    "role": "价值投资者",
    "description": "坚持价值投资理念，关注股息、估值和安全边际",
    "expertise": ["股息分析", "估值模型", "安全边际", "护城河分析", "长期持有"],
    "investment_style": "长期价值",
    "personality": "稳健耐心，重视风险控制，但可能错失快速上涨机会",
    "confidence_bias": -0.1,
}

SCALPER = {
    "role": "短线交易员",
    "description": "专注盘口和资金流向的短线交易者",
    "expertise": ["盘口分析", "资金流向", "龙虎榜", "日内交易", "短线技巧"],
    "investment_style": "超短线",
    "personality": "敏锐激进，反应迅速，但容易受噪音干扰",
    "confidence_bias": 0.08,
}

SENTIMENT_ANALYST = {
    "role": "情绪分析师",
    "description": "市场情绪和投资者行为学专家",
    "expertise": ["情绪指标", "资金流向", "舆情分析", "投资者行为", "贪婪恐惧指数"],
    "investment_style": "逆向投资",
    "personality": "善于捕捉极端情绪，但有时会过早入场",
    "confidence_bias": 0.0,
}

INDUSTRY_EXPERT = {
    "role": "行业专家",
    "description": "特定行业的深度研究者，了解行业周期和竞争格局",
    "expertise": ["行业周期", "竞争格局", "产业链分析", "政策影响", "技术趋势"],
    "investment_style": "行业轮动",
    "personality": "专业深入，但可能对行业外因素关注不足",
    "confidence_bias": 0.05,
}


ROLE_TEMPLATES = [
    TECHNICAL_ANALYST,
    FUNDAMENTAL_ANALYST,
    MACRO_ANALYST,
    MOMENTUM_TRADER,
    VALUE_INVESTOR,
    SCALPER,
    SENTIMENT_ANALYST,
    INDUSTRY_EXPERT,
]

NAMES = [
    "张伟", "李娜", "王芳", "刘洋", "陈静", "杨明", "赵强", "孙丽", "周涛", "吴敏",
    "郑鹏", "王秀英", "李明", "陈军", "林峰", "黄磊", "周杰", "吴磊", "徐斌", "孙浩",
    "马超", "朱艳", "胡平", "郭峰", "何琳", "高峰", "罗勇", "梁慧", "宋涛", "韩冰",
]


def generate_agent_id() -> str:
    return f"agent_{random.randint(10000, 99999)}"


def create_agent_template(role_template: dict, name: str = None) -> dict:
    if name is None:
        name = random.choice(NAMES)
    return {
        "name": name,
        **role_template,
    }
