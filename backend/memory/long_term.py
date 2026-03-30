from typing import List, Dict, Any, Optional
from datetime import datetime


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
