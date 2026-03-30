from typing import List, Dict, Any
import asyncio
from agents.base import Agent, Opinion, StockData
from memory.manager import MemoryManager


class DebateCoordinator:
    def __init__(self, memory_manager: MemoryManager = None):
        self.memory_manager = memory_manager or MemoryManager()
        self.current_round = 0
        self.discussion_history: List[Dict] = []

    async def run_debate(
        self,
        agents: List[Agent],
        stock_data: StockData,
        news: List[str],
        market_sentiment: str,
        rounds: int = 3,
    ) -> Dict[str, Any]:
        topic = f"关于{stock_data.symbol}({stock_data.name})未来走势的讨论"
        
        initial_opinions = await self._run_initial_analysis(
            agents, stock_data, news, market_sentiment
        )

        for round_num in range(1, rounds + 1):
            self.current_round = round_num
            
            round_discussion = await self._run_round(
                agents, topic, initial_opinions, round_num
            )
            
            self.discussion_history.append({
                "round": round_num,
                "discussion": round_discussion,
            })

        return {
            "initial_opinions": [o.model_dump() for o in initial_opinions],
            "discussion_history": self.discussion_history,
            "final_opinions": [o.model_dump() for o in initial_opinions],
        }

    async def _run_initial_analysis(
        self,
        agents: List[Agent],
        stock_data: StockData,
        news: List[str],
        market_sentiment: str,
    ) -> List[Opinion]:
        tasks = [agent.analyze(stock_data, news, market_sentiment) for agent in agents]
        opinions = await asyncio.gather(*tasks)
        
        for opinion in opinions:
            self.memory_manager.remember_analysis(
                opinion.agent_id,
                stock_data.symbol,
                opinion.model_dump(),
                round_num=0,
            )

        return opinions

    async def _run_round(
        self,
        agents: List[Agent],
        topic: str,
        current_opinions: List[Opinion],
        round_num: int,
    ) -> List[Dict]:
        round_results = []
        
        discussion_tasks = []
        for agent in agents:
            other_opinions = [o for o in current_opinions if o.agent_id != agent.agent_id]
            task = agent.discuss(topic, other_opinions, round_num)
            discussion_tasks.append((agent, task))

        results = await asyncio.gather(*[t[1] for t in discussion_tasks])
        
        for (agent, _), discussion in zip(discussion_tasks, results):
            self.memory_manager.remember_discussion(
                agent.agent_id,
                topic.split("(")[0].replace("关于", ""),
                discussion,
                round_num,
            )
            
            round_results.append({
                "agent_id": agent.agent_id,
                "agent_name": agent.name,
                "discussion": discussion,
            })

        return round_results
