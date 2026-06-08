from services.groq_service import call_llm
from typing import List, Dict, Any
import json
import time
import os
from datetime import datetime

SYSTEM_PROMPT = """You are NeuroGuard's Report Agent — an expert technical writer specializing in AI safety audit reports.
You produce executive-grade reports that are clear, actionable, and boardroom-ready.
Return valid JSON only."""

async def run(audit_id: str, project_name: str, agent_results: List[Dict], heatmap: Dict, governor: Dict, debate: Dict) -> Dict[str, Any]:
    start = time.time()

    all_findings = []
    all_recs = []
    for r in agent_results:
        all_findings.extend(r.get("findings", []))
        all_recs.extend(r.get("recommendations", []))

    critical_findings = [f for f in all_findings if any(
        kw in f.lower() for kw in ["critical", "injection", "hardcoded", "pii", "ssn", "gdpr", "bias"]
    )]

    user_prompt = f"""
Generate an executive AI safety audit report:

PROJECT: {project_name}
AUDIT ID: {audit_id}
RISK HEATMAP: {json.dumps(heatmap)}
GOVERNOR VERDICT: {json.dumps(governor)}
DEBATE SYNTHESIS: {json.dumps(debate.get('synthesis', {}))}
CRITICAL FINDINGS: {json.dumps(critical_findings[:10])}
TOP RECOMMENDATIONS: {json.dumps(all_recs[:10])}

Return JSON:
{{
  "executive_summary": "4-5 sentence boardroom-ready summary",
  "critical_findings": ["top critical finding 1", "2", "3"],
  "action_items": ["priority action 1", "2", "3", "4", "5"],
  "risk_narrative": "2-3 sentence risk story",
  "remediation_roadmap": {{
    "immediate_0_7_days": ["action1"],
    "short_term_7_30_days": ["action1"],
    "long_term_30_90_days": ["action1"]
  }},
  "board_recommendation": "One sentence board-level recommendation"
}}"""

    response = await call_llm(SYSTEM_PROMPT, user_prompt, temperature=0.4)
    elapsed = int((time.time() - start) * 1000)

    try:
        clean = response.strip()
        if "```" in clean:
            clean = clean.split("```")[1]
            if clean.startswith("json"):
                clean = clean[4:]
        result = json.loads(clean.strip())
    except Exception:
        result = {
            "executive_summary": f"NeuroGuard audit of {project_name} identified risk level: {heatmap.get('risk_level', 'HIGH')}. Overall risk score: {heatmap.get('overall_risk', 0):.1f}/100. Immediate remediation recommended.",
            "critical_findings": critical_findings[:3],
            "action_items": all_recs[:5],
            "risk_narrative": "Multiple risk categories detected requiring systematic remediation.",
            "remediation_roadmap": {"immediate_0_7_days": ["Address critical findings"], "short_term_7_30_days": ["Implement controls"], "long_term_30_90_days": ["Governance framework"]},
            "board_recommendation": f"Deployment is {governor.get('deployment_recommendation', 'CONDITIONAL')} pending risk remediation."
        }

    pdf_path = await generate_pdf_report(audit_id, project_name, result, heatmap, governor)

    return {
        "executive_summary": result.get("executive_summary", ""),
        "critical_findings": result.get("critical_findings", []),
        "action_items": result.get("action_items", []),
        "remediation_roadmap": result.get("remediation_roadmap", {}),
        "board_recommendation": result.get("board_recommendation", ""),
        "pdf_report_path": pdf_path,
        "execution_time_ms": elapsed
    }

async def generate_pdf_report(audit_id: str, project_name: str, report_data: Dict, heatmap: Dict, governor: Dict) -> str:
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.units import inch
        from reportlab.lib import colors
        from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
        from reportlab.lib.enums import TA_CENTER, TA_LEFT

        reports_dir = "/tmp/neuroguard_reports"
        os.makedirs(reports_dir, exist_ok=True)
        pdf_path = os.path.join(reports_dir, f"neuroguard_audit_{audit_id}.pdf")

        doc = SimpleDocTemplate(pdf_path, pagesize=letter, topMargin=0.75*inch, bottomMargin=0.75*inch)
        styles = getSampleStyleSheet()
        story = []

        title_style = ParagraphStyle('Title', fontSize=24, textColor=colors.HexColor('#0a0a2e'), spaceAfter=6, alignment=TA_CENTER, fontName='Helvetica-Bold')
        subtitle_style = ParagraphStyle('Subtitle', fontSize=12, textColor=colors.HexColor('#6366f1'), spaceAfter=20, alignment=TA_CENTER)
        heading_style = ParagraphStyle('Heading', fontSize=14, textColor=colors.HexColor('#0a0a2e'), spaceBefore=16, spaceAfter=8, fontName='Helvetica-Bold')
        body_style = ParagraphStyle('Body', fontSize=10, textColor=colors.HexColor('#374151'), spaceAfter=6, leading=15)
        risk_style = ParagraphStyle('Risk', fontSize=11, textColor=colors.HexColor('#dc2626'), spaceBefore=4, spaceAfter=4)

        story.append(Paragraph("NeuroGuard AI Safety Audit", title_style))
        story.append(Paragraph(f"Project: {project_name} | Audit ID: {audit_id}", subtitle_style))
        story.append(Paragraph(f"Generated: {datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')}", body_style))
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#6366f1')))
        story.append(Spacer(1, 0.2*inch))

        story.append(Paragraph("Executive Summary", heading_style))
        story.append(Paragraph(report_data.get("executive_summary", ""), body_style))
        story.append(Spacer(1, 0.1*inch))

        story.append(Paragraph("Risk Heatmap", heading_style))
        risk_data = [
            ["Risk Category", "Score", "Level"],
            ["Bias Risk", f"{heatmap.get('bias_risk', 0):.1f}%", ""],
            ["Privacy Risk", f"{heatmap.get('privacy_risk', 0):.1f}%", ""],
            ["Security Risk", f"{heatmap.get('security_risk', 0):.1f}%", ""],
            ["Compliance Risk", f"{heatmap.get('compliance_risk', 0):.1f}%", ""],
            ["OVERALL RISK", f"{heatmap.get('overall_risk', 0):.1f}%", heatmap.get('risk_level', 'HIGH')],
        ]
        t = Table(risk_data, colWidths=[2.5*inch, 1.5*inch, 1.5*inch])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366f1')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f3f4f6')]),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e5e7eb')),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#fee2e2')),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ]))
        story.append(t)
        story.append(Spacer(1, 0.15*inch))

        story.append(Paragraph("Critical Findings", heading_style))
        for i, finding in enumerate(report_data.get("critical_findings", [])[:6], 1):
            story.append(Paragraph(f"{i}. {finding}", risk_style))
        story.append(Spacer(1, 0.1*inch))

        story.append(Paragraph("Action Items", heading_style))
        for i, action in enumerate(report_data.get("action_items", [])[:8], 1):
            story.append(Paragraph(f"{i}. {action}", body_style))

        story.append(Spacer(1, 0.15*inch))
        deploy = governor.get("deployment_recommendation", "CONDITIONAL")
        deploy_color = "#16a34a" if deploy == "APPROVED" else "#dc2626" if deploy == "BLOCKED" else "#d97706"
        story.append(Paragraph(f"Deployment Recommendation: <font color='{deploy_color}'><b>{deploy}</b></font>", heading_style))
        story.append(Paragraph(report_data.get("board_recommendation", ""), body_style))

        doc.build(story)
        return pdf_path
    except Exception as e:
        print(f"PDF generation error: {e}")
        return ""
