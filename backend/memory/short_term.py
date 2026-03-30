from typing import List, Dict, Any
from datetime import datetime
from collections import deque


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
