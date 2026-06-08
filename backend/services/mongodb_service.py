import os
from motor.motor_asyncio import AsyncIOMotorClient
from dotenv import load_dotenv
from datetime import datetime
from typing import List, Optional, Dict, Any
import json

load_dotenv()

# ============================================================
# ⚠️  MONGODB_URI is loaded from .env — make sure it's set
MONGO_URI = os.getenv("MONGODB_URI", "mongodb://mongo:27017/neuroguard")
# ============================================================

client: Optional[AsyncIOMotorClient] = None
db = None

async def connect():
    global client, db
    client = AsyncIOMotorClient(MONGO_URI)
    db = client.neuroguard
    await db.audits.create_index("audit_id", unique=True)
    await db.audits.create_index("timestamp")
    print("✅ MongoDB connected")

async def disconnect():
    if client:
        client.close()

async def save_audit(audit_data: Dict[str, Any]) -> str:
    audit_data["timestamp"] = datetime.utcnow()
    result = await db.audits.insert_one(audit_data)
    return str(result.inserted_id)

async def get_audit(audit_id: str) -> Optional[Dict]:
    doc = await db.audits.find_one({"audit_id": audit_id})
    if doc:
        doc["_id"] = str(doc["_id"])
    return doc

async def get_all_audits(limit: int = 50) -> List[Dict]:
    cursor = db.audits.find({}, {"_id": 0}).sort("timestamp", -1).limit(limit)
    audits = []
    async for doc in cursor:
        audits.append(doc)
    return audits

async def get_audit_timeline(project_name: str) -> List[Dict]:
    cursor = db.audits.find(
        {"project_name": project_name},
        {"audit_id": 1, "timestamp": 1, "heatmap.overall_risk": 1, "status": 1, "_id": 0}
    ).sort("timestamp", 1)
    timeline = []
    async for doc in cursor:
        timeline.append(doc)
    return timeline

async def update_audit_status(audit_id: str, status: str):
    await db.audits.update_one(
        {"audit_id": audit_id},
        {"$set": {"status": status, "updated_at": datetime.utcnow()}}
    )

async def get_risk_trends() -> List[Dict]:
    pipeline = [
        {"$group": {
            "_id": {"$dateToString": {"format": "%Y-%m-%d", "date": "$timestamp"}},
            "avg_risk": {"$avg": "$heatmap.overall_risk"},
            "count": {"$sum": 1}
        }},
        {"$sort": {"_id": 1}},
        {"$limit": 30}
    ]
    cursor = db.audits.aggregate(pipeline)
    results = []
    async for doc in cursor:
        results.append(doc)
    return results

async def store_knowledge(key: str, value: Any):
    await db.knowledge_base.update_one(
        {"key": key},
        {"$set": {"key": key, "value": value, "updated_at": datetime.utcnow()}},
        upsert=True
    )

async def get_knowledge(key: str) -> Optional[Any]:
    doc = await db.knowledge_base.find_one({"key": key})
    return doc["value"] if doc else None
