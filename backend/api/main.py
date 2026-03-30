from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import asyncio
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from agents.registry import AgentRegistry
from agents.llm_client import LLMClient
from agents.base import StockData
from data.fetcher import StockDataFetcher, NewsFetcher, MarketSentimentFetcher
from swarm.coordinator import SwarmCoordinator
from memory.manager import MemoryManager

app = FastAPI(title="AutoStock API", version="1.0.0")

agent_registry = AgentRegistry()
llm_client = LLMClient()
stock_fetcher = StockDataFetcher()
news_fetcher = NewsFetcher()
sentiment_fetcher = MarketSentimentFetcher()
memory_manager = MemoryManager()
swarm_coordinator = SwarmCoordinator()


class PredictRequest(BaseModel):
    symbol: str
    use_llm: bool = True
    agent_count: int = 8
    debate_rounds: int = 3


class PredictResponse(BaseModel):
    success: bool
    data: Optional[dict] = None
    error: Optional[str] = None


@app.get("/")
async def root():
    return {"message": "AutoStock API", "version": "1.0.0"}


@app.get("/health")
async def health():
    return {"status": "healthy"}


@app.post("/predict", response_model=PredictResponse)
async def predict_stock(request: PredictRequest):
    try:
        stock_data = await stock_fetcher.get_stock_data(request.symbol)
        if not stock_data:
            raise HTTPException(status_code=404, detail="股票不存在")

        news = await news_fetcher.get_stock_news(request.symbol, stock_data.name)
        market_sentiment = await sentiment_fetcher.get_market_sentiment()

        agents = agent_registry.create_diverse_agents(
            count=request.agent_count,
            llm_client=llm_client if request.use_llm else None,
        )

        result = await swarm_coordinator.predict(
            agents=agents,
            stock_data=stock_data,
            news=news,
            market_sentiment=market_sentiment,
            debate_rounds=request.debate_rounds,
        )

        return PredictResponse(success=True, data=result)

    except Exception as e:
        return PredictResponse(success=False, error=str(e))


@app.get("/stock/{symbol}")
async def get_stock_info(symbol: str):
    stock_data = await stock_fetcher.get_stock_data(symbol)
    if not stock_data:
        raise HTTPException(status_code=404, detail="股票不存在")
    return stock_data.model_dump()


@app.get("/agents")
async def get_agents():
    agents = agent_registry.get_all_agents()
    return {
        "count": len(agents),
        "agents": [a.to_dict() for a in agents],
    }


if __name__ == "__main__":
    import uvicorn
    from config.settings import settings
    
    uvicorn.run(
        "main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
    )
