from fastapi import APIRouter, UploadFile, File, Form, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse, JSONResponse
from typing import List, Optional
import uuid
import asyncio
import json
from datetime import datetime

from agents import planner_agent, bias_agent, privacy_agent, security_agent, compliance_agent, governor_agent, debate_agent, report_agent
from services import mongodb_service, file_service, scoring_service

router = APIRouter(prefix="/api/audit", tags=["audit"])

@router.post("/run")
async def run_audit(
    background_tasks: BackgroundTasks,
    project_name: str = Form(...),
    description: str = Form(""),
    files: List[UploadFile] = File(...)
):
    audit_id = str(uuid.uuid4())[:8].upper()

    processed_files = []
    for f in files:
        content = await f.read()
        processed = await file_service.process_uploaded_file(f.filename, content)
        processed_files.append(processed)

    audit_record = {
        "audit_id": audit_id,
        "project_name": project_name,
        "description": description,
        "status": "RUNNING",
        "files_analyzed": [f["filename"] for f in processed_files],
        "timestamp": datetime.utcnow(),
        "heatmap": {},
        "agent_results": [],
        "debate_transcript": [],
        "governor_verdict": {},
        "executive_summary": "",
        "critical_findings": [],
        "action_items": []
    }
    await mongodb_service.save_audit(audit_record)

    background_tasks.add_task(execute_full_audit, audit_id, project_name, processed_files)

    return {"audit_id": audit_id, "status": "RUNNING", "message": f"Audit {audit_id} started"}

async def execute_full_audit(audit_id: str, project_name: str, files: list):
    try:
        planner_result = await planner_agent.run(files, ["bias", "privacy", "security", "compliance"])
        plan = planner_result.get("plan", {})

        bias_result, priv_result, sec_result = await asyncio.gather(
            bias_agent.run(files, plan),
            privacy_agent.run(files, plan),
            security_agent.run(files, plan)
        )

        comp_result = await compliance_agent.run(files, plan, bias_result, priv_result, sec_result)

        agent_results = [bias_result, priv_result, sec_result, comp_result]
        heatmap = scoring_service.build_heatmap(agent_results)

        all_findings = []
        for r in agent_results:
            all_findings.extend(r.get("findings", []))

        debate_result = await debate_agent.run(agent_results, all_findings)
        governor_result = await governor_agent.run(agent_results, heatmap, debate_result.get("synthesis", {}))
        report_result = await report_agent.run(audit_id, project_name, agent_results, heatmap, governor_result, debate_result)
        compliance_checklist = scoring_service.build_compliance_checklist(agent_results)

        final_record = {
            "audit_id": audit_id,
            "project_name": project_name,
            "status": "COMPLETED",
            "files_analyzed": [f["filename"] for f in files],
            "timestamp": datetime.utcnow(),
            "planner_plan": plan,
            "agent_results": agent_results,
            "heatmap": heatmap,
            "debate_transcript": debate_result.get("debate_transcript", []),
            "debate_synthesis": debate_result.get("synthesis", {}),
            "governor_verdict": governor_result,
            "executive_summary": report_result.get("executive_summary", ""),
            "critical_findings": report_result.get("critical_findings", []),
            "action_items": report_result.get("action_items", []),
            "remediation_roadmap": report_result.get("remediation_roadmap", {}),
            "compliance_checklist": compliance_checklist,
            "pdf_report_path": report_result.get("pdf_report_path", "")
        }

        await mongodb_service.db.audits.replace_one(
            {"audit_id": audit_id},
            final_record,
            upsert=True
        )
    except Exception as e:
        await mongodb_service.update_audit_status(audit_id, "FAILED")
        print(f"Audit {audit_id} failed: {e}")

@router.get("/status/{audit_id}")
async def get_audit_status(audit_id: str):
    audit = await mongodb_service.get_audit(audit_id)
    if not audit:
        raise HTTPException(status_code=404, detail="Audit not found")
    return {
        "audit_id": audit_id,
        "status": audit.get("status", "UNKNOWN"),
        "project_name": audit.get("project_name", ""),
        "timestamp": str(audit.get("timestamp", ""))
    }

@router.get("/result/{audit_id}")
async def get_audit_result(audit_id: str):
    audit = await mongodb_service.get_audit(audit_id)
    if not audit:
        raise HTTPException(404, "Audit not found")
    return audit

@router.get("/all")
async def get_all_audits():
    return await mongodb_service.get_all_audits(50)

@router.get("/timeline/{project_name}")
async def get_timeline(project_name: str):
    return await mongodb_service.get_audit_timeline(project_name)

@router.get("/trends")
async def get_risk_trends():
    return await mongodb_service.get_risk_trends()

@router.get("/datasets")
async def get_preloaded_datasets():
    return file_service.get_preloaded_datasets()

@router.get("/report/download/{audit_id}")
async def download_report(audit_id: str):
    audit = await mongodb_service.get_audit(audit_id)
    if not audit:
        raise HTTPException(404, "Audit not found")
    pdf_path = audit.get("pdf_report_path", "")
    if not pdf_path or not __import__("os").path.exists(pdf_path):
        raise HTTPException(404, "PDF report not found — try re-running the audit")
    return FileResponse(pdf_path, media_type="application/pdf", filename=f"neuroguard_{audit_id}.pdf")
