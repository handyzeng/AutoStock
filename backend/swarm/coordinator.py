from typing import List, Dict, Any
import asyncio
from agents.base import Agent, Opinion, StockData, Message
from agents.llm_client import LLMClient
from memory.manager import MemoryManager
import random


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


class OpinionAggregator:
    def __init__(self):
        pass

    def aggregate(self, opinions: List[Opinion]) -> Dict[str, Any]:
        if not opinions:
            return self._empty_result()

        prediction_counts = {}
        total_confidence = 0
        weighted_predictions = {"上涨": 0, "下跌": 0, "震荡": 0}

        for opinion in opinions:
            pred = opinion.prediction
            conf = opinion.confidence
            
            prediction_counts[pred] = prediction_counts.get(pred, 0) + 1
            total_confidence += conf
            weighted_predictions[pred] += conf

        final_prediction = max(prediction_counts, key=prediction_counts.get)
        avg_confidence = total_confidence / len(opinions) if opinions else 0

        confidence_score = prediction_counts[final_prediction] / len(opinions)
        
        consensus_strength = "强" if confidence_score > 0.7 else "中等" if confidence_score > 0.5 else "弱"

        agents_detail = [
            {
                "name": o.agent_name,
                "role": o.role,
                "prediction": o.prediction,
                "confidence": o.confidence,
                "reasoning": o.reasoning[:100] + "..." if len(o.reasoning) > 100 else o.reasoning,
            }
            for o in opinions
        ]

        return {
            "final_prediction": final_prediction,
            "confidence": avg_confidence,
            "consensus_strength": consensus_strength,
            "prediction_distribution": prediction_counts,
            "weighted_scores": weighted_predictions,
            "agent_count": len(opinions),
            "agents": agents_detail,
        }

    def _empty_result(self) -> Dict:
        return {
            "final_prediction": "震荡",
            "confidence": 0,
            "consensus_strength": "无",
            "prediction_distribution": {},
            "weighted_scores": {},
            "agent_count": 0,
            "agents": [],
        }


class SwarmCoordinator:
    def __init__(self):
        self.debate_coordinator = DebateCoordinator()
        self.aggregator = OpinionAggregator()

    async def predict(
        self,
        agents: List[Agent],
        stock_data: StockData,
        news: List[str],
        market_sentiment: str,
        debate_rounds: int = 3,
    ) -> Dict[str, Any]:
        debate_result = await self.debate_coordinator.run_debate(
            agents,
            stock_data,
            news,
            market_sentiment,
            debate_rounds,
        )

        final_opinions = debate_result.get("final_opinions", [])
        if final_opinions:
            opinions = [
                Opinion(**o) if isinstance(o, dict) else o 
                for o in final_opinions
            ]
            aggregation = self.aggregator.aggregate(opinions)
        else:
            aggregation = self.aggregator._empty_result()

        return {
            "stock": {
                "symbol": stock_data.symbol,
                "name": stock_data.name,
                "current_price": stock_data.current_price,
            },
            "prediction": aggregation,
            "debate_rounds": debate_rounds,
            "discussion_summary": self._summarize_discussion(debate_result),
        }

    def _summarize_discussion(self, debate_result: Dict) -> List[Dict]:
        summary = []
        for round_data in debate_result.get("discussion_history", []):
            round_num = round_data.get("round", 0)
            discussions = round_data.get("discussion", [])
            
            summary.append({
                "round": round_num,
                "message_count": len(discussions),
            })
        
        return summary
