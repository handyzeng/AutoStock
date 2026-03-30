from typing import List, Dict, Optional
import random
from .base import Agent, StockData, Opinion
from .roles import (
    ROLE_TEMPLATES,
    create_agent_template,
    generate_agent_id,
    NAMES,
)
from config.settings import settings
import json


class LLMStockAgent(Agent):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.llm_client = None

    def set_llm_client(self, client):
        self.llm_client = client

    async def analyze(
        self,
        stock_data: StockData,
        news: List[str],
        market_sentiment: str,
    ) -> Opinion:
        context = self._build_analysis_prompt(stock_data, news, market_sentiment)
        
        if self.llm_client:
            response = await self.llm_client.chat(context)
            opinion = self._parse_opinion(response)
            self.current_opinion = opinion
        else:
            opinion = self._default_opinion()
            self.current_opinion = opinion

        self.analysis_count += 1
        self.add_to_long_memory({
            "type": "analysis",
            "stock": stock_data.symbol,
            "opinion": opinion.model_dump(),
        })
        
        return opinion

    async def discuss(
        self,
        topic: str,
        other_opinions: List[Opinion],
        round_num: int,
    ) -> str:
        context = self._build_discuss_prompt(topic, other_opinions, round_num)
        
        if self.llm_client:
            response = await self.llm_client.chat(context)
        else:
            response = self._default_discussion()
        
        return response

    def _build_analysis_prompt(
        self,
        stock_data: StockData,
        news: List[str],
        market_sentiment: str,
    ) -> str:
        history_str = ""
        if stock_data.history:
            recent = stock_data.history[-10:]
            history_str = "\n近期行情:\n" + "\n".join([
                f"日期:{h.get('date', '')} 开盘:{h.get('open', 0):.2f} "
                f"收盘:{h.get('close', 0):.2f} 涨跌幅:{h.get('pct_chg', 0):.2f}%"
                for h in recent
            ])

        news_str = "\n相关新闻:\n" + "\n".join([f"- {n}" for n in news[:5]]) if news else "\n暂无新闻"

        prompt = f"""{self.get_context()}

请分析以下股票并给出你的预测：

股票信息:
- 股票代码: {stock_data.symbol}
- 股票名称: {stock_data.name}
- 当前价格: {stock_data.current_price:.2f}
- 涨跌额: {stock_data.change_percent:.2f}%
- 成交量: {stock_data.volume:,}
- 成交额: {stock_data.amount:,.0f}
- 换手率: {stock_data.turnover_rate:.2f}%
- 市盈率: {stock_data.pe or 'N/A'}
- 市净率: {stock_data.pb or 'N/A'}

{history_str}
{news_str}

市场情绪: {market_sentiment}

请给出以下格式的分析结论:
1. 预测走势: 上涨/下跌/震荡
2. 置信度: 0-100%
3. 目标价位: 预期价格(可选)
4. 分析理由: 200字以内的核心逻辑
5. 支撑证据: 2-3个关键依据

请直接给出结论，不需要过多铺垫。
"""
        return prompt

    def _build_discuss_prompt(
        self,
        topic: str,
        other_opinions: List[Opinion],
        round_num: int,
    ) -> str:
        opinions_str = "\n".join([
            f"- {o.agent_name}({o.role}): {o.prediction} "
            f"(置信度:{o.confidence*100:.0f}%) - {o.reasoning[:50]}..."
            for o in other_opinions
        ])

        prompt = f"""{self.get_context()}

当前是第{round_num}轮讨论。

讨论话题: {topic}

其他分析师的观点:
{opinions_str}

请结合以上观点，给出你的看法。你可以直接坚持自己的观点，也可以参考他人观点进行修正。
如果被说服，请说明理由；如果仍坚持己见，也请说明原因。

请直接表达你的观点，不要使用"我认为"之类的开场白。
"""
        return prompt

    def _parse_opinion(self, response: str) -> Opinion:
        lines = response.strip().split("\n")
        prediction = "震荡"
        confidence = 0.5
        reasoning = response
        target_price = None
        evidence = []

        for line in lines:
            if "上涨" in line and "下跌" not in line:
                prediction = "上涨"
            elif "下跌" in line and "上涨" not in line:
                prediction = "下跌"
            elif "震荡" in line or "盘整" in line:
                prediction = "震荡"
            
            if "%" in line and "置信" in line:
                try:
                    import re
                    nums = re.findall(r'\d+', line)
                    if nums:
                        confidence = int(nums[0]) / 100
                except:
                    pass

        confidence = max(0.3, min(0.95, confidence + self.confidence_bias))

        return Opinion(
            agent_id=self.agent_id,
            agent_name=self.name,
            role=self.role,
            prediction=prediction,
            confidence=confidence,
            target_price=target_price,
            reasoning=reasoning,
            supporting_evidence=evidence,
        )

    def _default_opinion(self) -> Opinion:
        predictions = ["上涨", "下跌", "震荡"]
        prediction = random.choice(predictions)
        confidence = random.uniform(0.5, 0.8)
        
        reasoning_map = {
            "上涨": "基于当前市场分析和资金流向，预计股价将震荡上行",
            "下跌": "考虑到市场情绪和技術面压力，预计股价可能承压",
            "下跌": "经过多维度分析，预计股价将在区间内震荡整理",
        }

        return Opinion(
            agent_id=self.agent_id,
            agent_name=self.name,
            role=self.role,
            prediction=prediction,
            confidence=confidence + self.confidence_bias,
            target_price=None,
            reasoning=reasoning_map.get(prediction, "综合分析得出结论"),
            supporting_evidence=[],
        )

    def _default_discussion(self) -> str:
        responses = [
            "我坚持自己的观点，当前的分析是基于我的专业判断。",
            "听了其他分析师的观点，我部分同意，但仍有自己的坚持。",
            "确实有一些值得参考的观点，我会适当调整我的判断。",
        ]
        return random.choice(responses)


class AgentRegistry:
    def __init__(self):
        self.agents: Dict[str, Agent] = {}

    def create_diverse_agents(
        self,
        count: int = 8,
        llm_client=None,
    ) -> List[Agent]:
        agents = []
        selected_roles = random.sample(ROLE_TEMPLATES, min(count, len(ROLE_TEMPLATES)))
        
        for i in range(count):
            role_idx = i % len(selected_roles)
            template = create_agent_template(selected_roles[role_idx])
            
            agent = LLMStockAgent(
                agent_id=generate_agent_id(),
                name=template["name"],
                role=template["role"],
                description=template["description"],
                expertise=template["expertise"],
                investment_style=template["investment_style"],
                personality=template["personality"],
                confidence_bias=template["confidence_bias"],
            )
            
            if llm_client:
                agent.set_llm_client(llm_client)
            
            self.agents[agent.agent_id] = agent
            agents.append(agent)

        return agents

    def get_agent(self, agent_id: str) -> Optional[Agent]:
        return self.agents.get(agent_id)

    def get_all_agents(self) -> List[Agent]:
        return list(self.agents.values())
