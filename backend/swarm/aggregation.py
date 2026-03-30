from typing import List, Dict, Any
from agents.base import Opinion


class OpinionAggregator:
    def __init__(self):
        pass

    def aggregate(self, opinions: List[Opinion]) -> Dict[str, Any]:
        if not opinions:
            return self._empty_result()

        prediction_counts = {}
        total_confidence = 0.0
        weighted_predictions = {"上涨": 0.0, "下跌": 0.0, "震荡": 0.0}

        for opinion in opinions:
            pred = opinion.prediction
            conf = float(opinion.confidence)
            
            prediction_counts[pred] = prediction_counts.get(pred, 0) + 1
            total_confidence += conf
            weighted_predictions[pred] += conf

        final_prediction = max(prediction_counts, key=prediction_counts.get)
        avg_confidence = total_confidence / len(opinions) if opinions else 0.0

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
