from fastapi import APIRouter
from services import mongodb_service

router = APIRouter(prefix="/api/reports", tags=["reports"])

@router.get("/summary")
async def get_summary():
    audits = await mongodb_service.get_all_audits(100)
    if not audits:
        return {"total_audits": 0, "avg_risk": 0, "critical_count": 0}
    total = len(audits)
    risks = [a.get("heatmap", {}).get("overall_risk", 0) for a in audits]
    avg_risk = sum(risks) / max(total, 1)
    critical = sum(1 for r in risks if r >= 80)
    return {
        "total_audits": total,
        "avg_risk": round(avg_risk, 1),
        "critical_count": critical,
        "high_count": sum(1 for r in risks if 60 <= r < 80),
        "medium_count": sum(1 for r in risks if 40 <= r < 60),
        "low_count": sum(1 for r in risks if r < 40)
    }

@router.get("/trends")
async def get_trends():
    return await mongodb_service.get_risk_trends()
