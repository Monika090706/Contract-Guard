"""Corporate report generator for PDF (ReportLab) and plain-text exports."""
import io
from datetime import datetime
from typing import Any, Dict, List
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


def generate_text_report(contract_data: Dict[str, Any]) -> str:
    """Generate a clean, structured plain-text (.txt) audit and redline report."""
    title = contract_data.get("title", "Contract Analysis")
    contract_id = contract_data.get("id", "N/A")
    created_at = contract_data.get("created_at", datetime.utcnow().strftime("%Y-%m-%d %H:%M:%S"))
    overall_score = contract_data.get("risk_score_100", 0)
    severity = contract_data.get("severity", "LOW").upper()
    exec_summary = contract_data.get("executive_summary", "Review complete. No critical anomalies detected.")
    clauses = contract_data.get("clauses", [])
    redlines = contract_data.get("redlines", [])
    audit_events = contract_data.get("audit_logs", [])
    pii_summary = contract_data.get("pii_summary", {})

    divider = "=" * 80
    sub_divider = "-" * 80

    lines = [
        divider,
        "CONTRACTGUARD AI — AUTONOMOUS LEGAL AUDIT & RISK REPORT",
        divider,
        f"Contract Title : {title}",
        f"Contract ID    : {contract_id}",
        f"Generated At   : {created_at} UTC",
        f"Overall Risk   : {overall_score}/100 [{severity}]",
        divider,
        "",
        "1. EXECUTIVE SUMMARY & BRIEFING",
        sub_divider,
        exec_summary,
        "",
        "2. KEY CLAUSE ANALYSIS & POLICY COMPLIANCE",
        sub_divider,
    ]

    if not clauses:
        lines.append("No isolated clauses cataloged.")
    else:
        for idx, cl in enumerate(clauses, start=1):
            tag = cl.get("type_tag", "general").upper()
            status = cl.get("compliance_status", "pending").upper()
            score = cl.get("risk_score", 0.0)
            notes = cl.get("compliance_notes", "Standard evaluation.")
            text_snippet = cl.get("text", "").strip()[:180] + "..." if len(cl.get("text", "")) > 180 else cl.get("text", "")
            lines.extend([
                f"[{idx}] CLAUSE TYPE: {tag} | STATUS: {status} | RISK: {score}",
                f"    Text: {text_snippet}",
                f"    Policy Assessment: {notes}",
                "",
            ])

    lines.extend([
        "3. PROPOSED COUNTER-OFFER REDLINES & NEGOTIATION RECOMMENDATIONS",
        sub_divider,
    ])

    if not redlines:
        lines.append("No clauses require redline modifications under current corporate policy.")
    else:
        for idx, rl in enumerate(redlines, start=1):
            c_type = rl.get("clause_type", "general").upper()
            rationale = rl.get("rationale", "")
            orig = rl.get("original", "").strip()
            prop = rl.get("proposed_redline", "").strip()
            lines.extend([
                f"Redline Item #{idx} [{c_type}]",
                f"  Rationale: {rationale}",
                f"  [-] Original Clause:  {orig}",
                f"  [+] Proposed Redline: {prop}",
                "",
            ])

    lines.extend([
        "4. SECURITY AUDIT & PII REDACTION SUMMARY",
        sub_divider,
        f"  Emails Redacted:       {pii_summary.get('emails', 0)}",
        f"  Phone Numbers Redacted:{pii_summary.get('phones', 0)}",
        f"  SSNs Redacted:         {pii_summary.get('ssns', 0)}",
        f"  Credit Cards Redacted: {pii_summary.get('credit_cards', 0)}",
        "",
        "5. LEGAL COUNSEL DECISION & SIGN-OFF",
        sub_divider,
        f"  Decision Status: {contract_data.get('approval_decision', 'PENDING REVIEW').upper()}",
        f"  Counsel Notes:   {contract_data.get('approval_comments', 'No comments submitted.')}",
        "",
        divider,
        "End of ContractGuard AI Analysis Report.",
        divider,
    ])

    return "\n".join(lines)


def generate_pdf_report(contract_data: Dict[str, Any]) -> bytes:
    """Generate a styled corporate PDF report using ReportLab with tables and scorecards."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Heading1"],
        fontName="Helvetica-Bold",
        fontSize=20,
        leading=24,
        textColor=colors.HexColor("#0F172A"),
        spaceAfter=6,
    )
    subtitle_style = ParagraphStyle(
        "ReportSubtitle",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=10,
        leading=14,
        textColor=colors.HexColor("#475569"),
        spaceAfter=15,
    )
    heading_style = ParagraphStyle(
        "SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=17,
        textColor=colors.HexColor("#1E293B"),
        spaceBefore=12,
        spaceAfter=6,
    )
    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["Normal"],
        fontName="Helvetica",
        fontSize=9,
        leading=13,
        textColor=colors.HexColor("#334155"),
    )
    code_style = ParagraphStyle(
        "CodeText",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#0F172A"),
    )

    story = []

    # 1. Header Banner
    story.append(Paragraph("CONTRACTGUARD AI", title_style))
    story.append(
        Paragraph(
            "Autonomous Multi-Agent Legal Review Platform & Risk Intelligence Report",
            subtitle_style,
        )
    )
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0284C7"), spaceAfter=15))

    # 2. Metadata & Risk Scorecard Table
    title = contract_data.get("title", "Legal Document")
    contract_id = str(contract_data.get("id", "N/A"))
    date_str = datetime.utcnow().strftime("%B %d, %Y - %H:%M UTC")
    overall_score = contract_data.get("risk_score_100", 0)
    severity = str(contract_data.get("severity", "LOW")).upper()

    # Color code severity
    sev_color = colors.HexColor("#10B981")  # green
    if severity == "CRITICAL":
        sev_color = colors.HexColor("#EF4444")  # red
    elif severity == "HIGH":
        sev_color = colors.HexColor("#F97316")  # orange
    elif severity == "MEDIUM":
        sev_color = colors.HexColor("#F59E0B")  # amber

    meta_table_data = [
        [
            Paragraph("<b>Contract Title:</b>", body_style),
            Paragraph(title, body_style),
            Paragraph("<b>Risk Score:</b>", body_style),
            Paragraph(f"<b>{overall_score} / 100</b>", body_style),
        ],
        [
            Paragraph("<b>Contract ID:</b>", body_style),
            Paragraph(contract_id, body_style),
            Paragraph("<b>Severity:</b>", body_style),
            Paragraph(f"<b>{severity}</b>", ParagraphStyle("Sev", parent=body_style, textColor=sev_color)),
        ],
        [
            Paragraph("<b>Audit Timestamp:</b>", body_style),
            Paragraph(date_str, body_style),
            Paragraph("<b>Flagged Violations:</b>", body_style),
            Paragraph(str(contract_data.get("flagged_clauses", 0)), body_style),
        ],
    ]

    meta_table = Table(meta_table_data, colWidths=[110, 160, 110, 150])
    meta_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#CBD5E1")),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(meta_table)
    story.append(Spacer(1, 15))

    # 3. Executive Summary
    story.append(Paragraph("1. Executive Briefing & Key Takeaways", heading_style))
    exec_summary = contract_data.get("executive_summary", "Review complete. All clauses evaluated against baseline policies.")
    # Split paragraphs
    for p in exec_summary.split("\n"):
        if p.strip():
            story.append(Paragraph(p.strip(), body_style))
            story.append(Spacer(1, 4))
    story.append(Spacer(1, 10))

    # 4. Redline Recommendations Table
    story.append(Paragraph("2. Redline Recommendations & Counter-Drafts", heading_style))
    redlines = contract_data.get("redlines", [])
    if redlines:
        redline_rows = [
            [
                Paragraph("<b>Clause Type & Rationale</b>", body_style),
                Paragraph("<b>Original Clause</b>", body_style),
                Paragraph("<b>Proposed Redline</b>", body_style),
            ]
        ]
        for rl in redlines:
            c_tag = rl.get("clause_type", "General").upper()
            rat = rl.get("rationale", "")
            orig_txt = rl.get("original", "").strip()[:240] + ("..." if len(rl.get("original", "")) > 240 else "")
            prop_txt = rl.get("proposed_redline", "").strip()[:240] + ("..." if len(rl.get("proposed_redline", "")) > 240 else "")

            redline_rows.append([
                Paragraph(f"<b>{c_tag}</b><br/><font color='#64748B'>{rat}</font>", body_style),
                Paragraph(f"<font color='#B91C1C'>{orig_txt}</font>", code_style),
                Paragraph(f"<font color='#15803D'>{prop_txt}</font>", code_style),
            ])

        rl_table = Table(redline_rows, colWidths=[130, 200, 200])
        rl_table.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E2E8F0")),
                ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#94A3B8")),
                ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("TOPPADDING", (0, 0), (-1, -1), 5),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ])
        )
        story.append(rl_table)
    else:
        story.append(Paragraph("No critical redlines required; contract conforms to corporate risk thresholds.", body_style))

    story.append(Spacer(1, 15))

    # 5. Security & PII Redaction Summary
    story.append(Paragraph("3. Security Audit & PII Protection Trail", heading_style))
    pii = contract_data.get("pii_summary", {})
    pii_text = (
        f"Automated security scrubbing identified and masked: <b>{pii.get('emails', 0)} emails</b>, "
        f"<b>{pii.get('phones', 0)} phone numbers</b>, <b>{pii.get('ssns', 0)} SSNs</b>, and "
        f"<b>{pii.get('credit_cards', 0)} payment identifiers</b>. Encrypted at rest via Fernet AES-128."
    )
    story.append(Paragraph(pii_text, body_style))
    story.append(Spacer(1, 15))

    # 6. Legal Counsel Decision Box
    story.append(Paragraph("4. Legal Counsel Decision & Sign-Off", heading_style))
    decision = contract_data.get("approval_decision", "PENDING_REVIEW").upper()
    comments = contract_data.get("approval_comments", "No comments recorded.")
    approval_table_data = [
        [
            Paragraph("<b>Final Status:</b>", body_style),
            Paragraph(f"<b>{decision}</b>", body_style),
        ],
        [
            Paragraph("<b>Counsel Notes:</b>", body_style),
            Paragraph(comments, body_style),
        ],
    ]
    app_table = Table(approval_table_data, colWidths=[100, 430])
    app_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F1F5F9")),
            ("BOX", (0, 0), (-1, -1), 1, colors.HexColor("#64748B")),
            ("INNERGRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ])
    )
    story.append(app_table)

    # Build PDF into memory
    doc.build(story)
    return buffer.getvalue()
