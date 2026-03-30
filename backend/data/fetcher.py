from typing import List, Dict, Optional
import random
from datetime import datetime, timedelta
from agents.base import StockData
import requests


class StockDataFetcher:
    def __init__(self, tushare_token: str = None):
        self.tushare_token = tushare_token
        self._cache: Dict = {}

    async def get_stock_data(self, symbol: str) -> Optional[StockData]:
        if symbol in self._cache:
            return self._cache[symbol]

        try:
            if self.tushare_token:
                data = await self._fetch_from_tushare(symbol)
            else:
                data = self._generate_mock_data(symbol)

            if data:
                self._cache[symbol] = data
            return data

        except Exception as e:
            print(f"获取股票数据失败: {e}")
            return self._generate_mock_data(symbol)

    async def _fetch_from_tushare(self, symbol: str) -> Optional[StockData]:
        import pandas as pd
        
        url = "http://api.tushare.pro"
        api = requests.post(
            url,
            json={
                "api_name": "daily",
                "token": self.tushare_token,
                "fields": "ts_code,open,high,low,close,vol,amount,pct_chg,turn",
                "ts_code": self._convert_symbol(symbol),
                "start_date": (datetime.now() - timedelta(days=30)).strftime("%Y%m%d"),
            },
            timeout=10,
        )
        
        data = api.json()
        if data.get("code") == 0:
            df = pd.DataFrame(data["data"])
            df = df.sort_values("trade_date")
            
            latest = df.iloc[-1]
            history = [
                {
                    "date": row["trade_date"],
                    "open": row["open"],
                    "high": row["high"],
                    "low": row["low"],
                    "close": row["close"],
                    "volume": row["vol"],
                    "pct_chg": row["pct_chg"],
                }
                for _, row in df.tail(30).iterrows()
            ]

            return StockData(
                symbol=symbol,
                name=self._get_stock_name(symbol),
                current_price=float(latest["close"]),
                change_percent=float(latest["pct_chg"]),
                volume=int(latest["vol"]),
                amount=float(latest.get("amount", 0)),
                high=float(latest["high"]),
                low=float(latest["low"]),
                open=float(latest["open"]),
                pre_close=float(latest.get("pre_close", latest["close"])),
                turnover_rate=float(latest.get("turn", 0)),
                history=history,
            )

        return None

    def _generate_mock_data(self, symbol: str) -> StockData:
        base_price = random.uniform(10, 200)
        change = random.uniform(-5, 5)
        
        history = []
        current = base_price
        for i in range(30, 0, -1):
            date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
            open_p = current * random.uniform(0.98, 1.02)
            close_p = current * random.uniform(0.97, 1.03)
            high_p = max(open_p, close_p) * random.uniform(1.0, 1.02)
            low_p = min(open_p, close_p) * random.uniform(0.98, 1.0)
            volume = random.randint(1000000, 50000000)
            pct_chg = (close_p - current) / current * 100
            
            history.append({
                "date": date,
                "open": round(open_p, 2),
                "high": round(high_p, 2),
                "low": round(low_p, 2),
                "close": round(close_p, 2),
                "volume": volume,
                "pct_chg": round(pct_chg, 2),
            })
            current = close_p

        current_price = history[-1]["close"]
        change_percent = (current_price - history[-2]["close"]) / history[-2]["close"] * 100

        return StockData(
            symbol=symbol,
            name=self._get_stock_name(symbol),
            current_price=current_price,
            change_percent=round(change_percent, 2),
            volume=random.randint(1000000, 50000000),
            amount=random.uniform(1e9, 1e11),
            high=current_price * 1.05,
            low=current_price * 0.95,
            open=history[-1]["open"],
            pre_close=history[-2]["close"],
            turnover_rate=random.uniform(1, 10),
            pe=random.uniform(10, 50),
            pb=random.uniform(1, 10),
            market_cap=random.uniform(1e10, 1e12),
            history=history,
        )

    def _convert_symbol(self, symbol: str) -> str:
        if symbol.startswith("6"):
            return f"{symbol}.SH"
        elif symbol.startswith(("0", "3")):
            return f"{symbol}.SZ"
        return symbol

    def _get_stock_name(self, symbol: str) -> str:
        names = {
            "600519": "贵州茅台",
            "000858": "五粮液",
            "601318": "中国平安",
            "600036": "招商银行",
            "000001": "平安银行",
            "600900": "长江电力",
            "601888": "中国中免",
            "300750": "宁德时代",
            "002475": "立讯精密",
            "600276": "恒瑞医药",
        }
        return names.get(symbol, f"股票{symbol}")


class NewsFetcher:
    def __init__(self):
        pass

    async def get_stock_news(self, symbol: str, name: str) -> List[str]:
        mock_news = [
            f"{name}发布最新财报，营收同比增长15%",
            f"机构上调{name}目标价至新高",
            f"{name}获得重大合同订单",
            f"分析师看好{name}未来发展",
            f"{name}所属板块今日表现强势",
            f"北向资金净买入{name}超过亿元",
            f"{name}技术面出现买入信号",
        ]
        
        selected = random.sample(mock_news, min(3, len(mock_news)))
        return selected


class MarketSentimentFetcher:
    def __init__(self):
        pass

    async def get_market_sentiment(self) -> str:
        sentiments = [
            "市场情绪偏多，投资者参与积极",
            "市场情绪谨慎，观望气氛浓厚",
            "市场情绪分化，板块轮动明显",
            "市场情绪乐观，量价齐升",
            "市场情绪谨慎，赚钱效应一般",
        ]
        return random.choice(sentiments)
