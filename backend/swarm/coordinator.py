from typing import List, Dict, Any
from agents.base import Agent, Opinion, StockData
from swarm.debate import DebateCoordinator
from swarm.aggregation import OpinionAggregator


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
