from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from collections import deque
import json


class ShortTermMemory:
    def __init__(self, max_size: int = 50):
        self.max_size = max_size
        self._memory: deque = deque(maxlen=max_size)

    def add(self, item: Any):
        self._memory.append({
            "content": item,
            "timestamp": datetime.now().isoformat(),
        })

    def get_recent(self, count: int = 10) -> List[Dict]:
        items = list(self._memory)[-count:]
        return items

    def clear(self):
        self._memory.clear()

    def __len__(self):
        return len(self._memory)

    def __iter__(self):
        return iter(self._memory)


class LongTermMemory:
    def __init__(self, max_size: int = 500):
        self.max_size = max_size
        self._memory: List[Dict] = []
        self._index: Dict[str, List[int]] = {}

    def add(self, item: Dict[str, Any], tags: List[str] = None):
        memory_item = {
            **item,
            "timestamp": datetime.now().isoformat(),
            "tags": tags or [],
        }
        
        self._memory.append(memory_item)
        
        if tags:
            for tag in tags:
                if tag not in self._index:
                    self._index[tag] = []
                self._index[tag].append(len(self._memory) - 1)

        if len(self._memory) > self.max_size:
            self._memory.pop(0)
            self._rebuild_index()

    def search(
        self,
        query: str = None,
        tags: List[str] = None,
        since: datetime = None,
        limit: int = 50,
    ) -> List[Dict]:
        results = []

        for item in reversed(self._memory):
            if query and query.lower() not in str(item).lower():
                continue
            
            if tags:
                if not any(tag in item.get("tags", []) for tag in tags):
                    continue
            
            if since:
                item_time = datetime.fromisoformat(item["timestamp"])
                if item_time < since:
                    continue
            
            results.append(item)
            
            if len(results) >= limit:
                break

        return results

    def get_by_tag(self, tag: str, limit: int = 50) -> List[Dict]:
        if tag not in self._index:
            return []
        
        indices = self._index[tag][-limit:]
        return [self._memory[i] for i in indices]

    def _rebuild_index(self):
        self._index.clear()
        for i, item in enumerate(self._memory):
            for tag in item.get("tags", []):
                if tag not in self._index:
                    self._index[tag] = []
                self._index[tag].append(i)

    def get_stats(self) -> Dict:
        return {
            "total_items": len(self._memory),
            "indexed_tags": len(self._index),
            "oldest": self._memory[0]["timestamp"] if self._memory else None,
            "newest": self._memory[-1]["timestamp"] if self._memory else None,
        }

    def __len__(self):
        return len(self._memory)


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
