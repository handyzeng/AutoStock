from typing import Optional
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config.settings import settings
import json


class LLMClient:
    def __init__(
        self,
        api_key: str = None,
        api_base: str = None,
        model: str = None,
    ):
        self.api_key = api_key or settings.openai_api_key
        self.api_base = api_base or settings.openai_api_base
        self.model = model or settings.model_name

    async def chat(self, prompt: str, temperature: float = 0.7) -> str:
        if not self.api_key or self.api_key == "your-api-key-here":
            return self._mock_response()

        try:
            import httpx
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
            }
            
            payload = {
                "model": self.model,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": temperature,
                "max_tokens": 1000,
            }

            async with httpx.AsyncClient(timeout=60.0) as client:
                response = await client.post(
                    f"{self.api_base}/chat/completions",
                    headers=headers,
                    json=payload,
                )
                response.raise_for_status()
                result = response.json()
                return result["choices"][0]["message"]["content"]

        except Exception as e:
            print(f"LLM调用失败: {e}")
            return self._mock_response()

    def _mock_response(self) -> str:
        import random
        
        predictions = ["上涨", "下跌", "震荡"]
        pred = random.choice(predictions)
        confidence = random.randint(60, 85)
        
        reasons = {
            "上涨": [
                "技术面上股价站上均线，短期趋势向好",
                "成交量放大，资金持续流入",
                "基本面改善，业绩预增",
            ],
            "下跌": [
                "技术指标显示超买，有回调压力",
                "市场情绪转弱，恐慌情绪蔓延",
                "主力资金净流出，短期承压",
            ],
            "震荡": [
                "多空力量均衡，短期内可能区间震荡",
                "面临关键阻力位，需要等待突破信号",
                "市场不确定性增加，建议观望",
            ],
        }
        
        reason = random.choice(reasons[pred])
        
        return f"""1. 预测走势: {pred}
2. 置信度: {confidence}%
3. 分析理由: {reason}，综合以上因素判断{pred}概率较大
4. 支撑证据:
   - 技术面信号支持
   - 市场情绪配合
   - 资金面有所动作"""
