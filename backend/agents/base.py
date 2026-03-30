from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime
import json
import uuid


class Message(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    sender_id: str
    sender_name: str
    content: str
    timestamp: datetime = Field(default_factory=datetime.now)
    round_num: int = 0


class Opinion(BaseModel):
    agent_id: str
    agent_name: str
    role: str
    prediction: str  # "上涨", "下跌", "震荡"
    confidence: float  # 0-1
    target_price: Optional[float] = None
    reasoning: str
    supporting_evidence: List[str] = Field(default_factory=list)
    timestamp: datetime = Field(default_factory=datetime.now)


class StockData(BaseModel):
    symbol: str
    name: str
    current_price: float
    change_percent: float
    volume: int
    amount: float
    high: float
    low: float
    open: float
    pre_close: float
    turnover_rate: float
    pe: Optional[float] = None
    pb: Optional[float] = None
    market_cap: Optional[float] = None
    history: List[Dict[str, Any]] = Field(default_factory=list)


class Agent(ABC):
    def __init__(
        self,
        agent_id: str,
        name: str,
        role: str,
        description: str,
        expertise: List[str],
        investment_style: str,
        personality: str,
        confidence_bias: float = 0.0,
    ):
        self.agent_id = agent_id
        self.name = name
        self.role = role
        self.description = description
        self.expertise = expertise
        self.investment_style = investment_style
        self.personality = personality
        self.confidence_bias = confidence_bias
        self.short_memory: List[Message] = []
        self.long_memory: List[Dict] = []
        self.current_opinion: Optional[Opinion] = None
        self.analysis_count = 0

    def add_to_short_memory(self, message: Message):
        self.short_memory.append(message)
        if len(self.short_memory) > 50:
            self.short_memory = self.short_memory[-50:]

    def add_to_long_memory(self, content: Dict):
        self.long_memory.append({
            **content,
            "timestamp": datetime.now().isoformat()
        })
        if len(self.long_memory) > 200:
            self.long_memory = self.long_memory[-200:]

    def get_context(self) -> str:
        context_parts = [
            f"你是{self.name}，{self.description}",
            f"你的专业领域: {', '.join(self.expertise)}",
            f"投资风格: {self.investment_style}",
            f"个人特点: {self.personality}",
        ]
        return "\n".join(context_parts)

    @abstractmethod
    async def analyze(
        self,
        stock_data: StockData,
        news: List[str],
        market_sentiment: str,
    ) -> Opinion:
        pass

    @abstractmethod
    async def discuss(
        self,
        topic: str,
        other_opinions: List[Opinion],
        round_num: int,
    ) -> str:
        pass

    def to_dict(self) -> Dict:
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "role": self.role,
            "description": self.description,
            "expertise": self.expertise,
            "investment_style": self.investment_style,
            "personality": self.personality,
        }
