from typing import List, Dict
from memory.short_term import ShortTermMemory
from memory.long_term import LongTermMemory


class MemoryManager:
    def __init__(self):
        self.short_term = ShortTermMemory()
        self.long_term = LongTermMemory()

    def remember_analysis(
        self,
        agent_id: str,
        stock_symbol: str,
        opinion: Dict,
        round_num: int = 0,
    ):
        self.short_term.add({
            "type": "opinion",
            "agent_id": agent_id,
            "stock": stock_symbol,
            "opinion": opinion,
            "round": round_num,
        })

        self.long_term.add(
            {
                "type": "analysis",
                "agent_id": agent_id,
                "stock": stock_symbol,
                "opinion": opinion,
                "round": round_num,
            },
            tags=[stock_symbol, agent_id, "analysis"],
        )

    def remember_discussion(
        self,
        agent_id: str,
        stock_symbol: str,
        message: str,
        round_num: int,
    ):
        self.short_term.add({
            "type": "discussion",
            "agent_id": agent_id,
            "stock": stock_symbol,
            "message": message,
            "round": round_num,
        })

    def get_conversation_history(
        self,
        stock_symbol: str = None,
        round_num: int = None,
        limit: int = 20,
    ) -> List[Dict]:
        recent = self.short_term.get_recent(limit)
        
        if stock_symbol:
            recent = [r for r in recent if r.get("content", {}).get("stock") == stock_symbol]
        
        if round_num is not None:
            recent = [r for r in recent if r.get("content", {}).get("round") == round_num]
        
        return recent

    def consolidate_to_long_term(self):
        for item in self.short_term.get_recent():
            if item.get("content", {}).get("type") == "opinion":
                self.long_term.add(item["content"])
        
        self.short_term.clear()
