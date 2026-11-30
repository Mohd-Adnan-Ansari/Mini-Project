import os
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT

def generate_pdf_report(analysis, output_path):
    """
    Generates a PDF analysis report using ReportLab.
    """
    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    # Color palette
    charcoal = colors.HexColor('#0F172A')
    teal = colors.HexColor('#0D9488')
    light_bg = colors.HexColor('#F8FAFC')
    text_color = colors.HexColor('#1E293B')
    green = colors.HexColor('#0D9488')
    gray = colors.HexColor('#64748B')
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=charcoal,
        alignment=TA_CENTER
    )
    
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=gray,
        alignment=TA_CENTER
    )
    
    h1_style = ParagraphStyle(
        'SectionH1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=charcoal,
        spaceAfter=6
    )
    
    normal_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9,
        leading=13,
        textColor=text_color
    )
    
    bold_style = ParagraphStyle(
        'BodyBold',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=9,
        leading=13,
        textColor=text_color
    )

    # Header
    story.append(Paragraph("ATS Resume Checker — Analysis Report", title_style))
    story.append(Spacer(1, 4))
    story.append(Paragraph("Goel Institute of Technology & Management, Lucknow | CSE (AI & ML)", subtitle_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1.5, color=teal, spaceAfter=12))

    # Meta Info Table
    date_str = analysis.analysis_date_ist.strftime('%B %d, %Y at %I:%M %p') if hasattr(analysis, 'analysis_date_ist') and analysis.analysis_date_ist else (analysis.analysis_date.strftime('%B %d, %Y at %I:%M %p') if analysis.analysis_date else datetime.now().strftime('%B %d, %Y'))
    meta_data = [
        [Paragraph(f"<b>Filename:</b> {analysis.filename}", normal_style),
         Paragraph(f"<b>Date:</b> {date_str}", normal_style)],
        [Paragraph(f"<b>Applicant Name:</b> {analysis.contact_info.get('name') or 'Not Detected'}", normal_style),
         Paragraph(f"<b>Email:</b> {analysis.contact_info.get('email') or 'Not Detected'}", normal_style)]
    ]
    meta_table = Table(meta_data, colWidths=[270, 270])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), light_bg),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOX', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB'))
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 14))

    # Score Card Banner
    score = analysis.ats_score
    score_color = green if score >= 75 else (colors.HexColor('#F59E0B') if score >= 50 else colors.HexColor('#EF4444'))
    
    score_data = [
        [
            Paragraph(f"<font color='{score_color.hexval()}' size=28><b>{score}/100</b></font><br/><b>Overall Estimated ATS Score</b>", ParagraphStyle('Score', alignment=TA_CENTER, fontName='Helvetica')),
            Paragraph(f"<b>Job Description Compatibility:</b> {str(analysis.job_similarity) + '%' if analysis.job_similarity is not None else 'General Analysis (No JD)'}<br/>"
                      f"<b>Extracted Skills:</b> {len(analysis.extracted_skills)} technical skills detected<br/>"
                      f"<b>Detected Sections:</b> {len(analysis.detected_sections)} of 8 standard sections", normal_style)
        ]
    ]
    score_table = Table(score_data, colWidths=[200, 340])
    score_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), light_bg),
        ('PADDING', (0, 0), (-1, -1), 10),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('BOX', (0, 0), (-1, -1), 1, score_color)
    ]))
    story.append(score_table)
    story.append(Spacer(1, 14))

    # 1. Score Breakdown Table
    story.append(Paragraph("1. ATS Score Breakdown", h1_style))
    breakdown = analysis.score_breakdown
    breakdown_data = [
        [Paragraph("<b>Category</b>", bold_style), Paragraph("<b>Score</b>", bold_style), Paragraph("<b>Max</b>", bold_style), Paragraph("<b>Evaluation Details</b>", bold_style)]
    ]
    
    cat_names = [
        ('formatting', 'Formatting & Layout'),
        ('keywords', 'Keyword Matching'),
        ('skills', 'Skills Matching'),
        ('sections', 'Section Completeness'),
        ('contact', 'Contact Information'),
        ('readability', 'Readability & Action Verbs')
    ]
    
    for key, label in cat_names:
        item = breakdown.get(key, {'score': 0, 'max': 0, 'details': 'N/A'})
        breakdown_data.append([
            Paragraph(label, normal_style),
            Paragraph(str(item.get('score', 0)), normal_style),
            Paragraph(str(item.get('max', 0)), normal_style),
            Paragraph(str(item.get('details', '')), normal_style)
        ])
        
    breakdown_table = Table(breakdown_data, colWidths=[120, 45, 45, 330])
    breakdown_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), charcoal),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
        ('PADDING', (0, 0), (-1, -1), 5),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, light_bg])
    ]))
    story.append(breakdown_table)
    story.append(Spacer(1, 14))

    # 2. Extracted Skills
    story.append(Paragraph("2. Extracted Skills", h1_style))
    skills_text = ", ".join(analysis.extracted_skills) if analysis.extracted_skills else "No standard skills detected."
    story.append(Paragraph(skills_text, normal_style))
    story.append(Spacer(1, 10))

    # 3. Keywords Analysis (if JD provided)
    if analysis.matched_keywords or analysis.missing_keywords:
        story.append(Paragraph("3. Target Job Description Keywords", h1_style))
        matched_str = ", ".join(analysis.matched_keywords[:15]) if analysis.matched_keywords else "None"
        missing_str = ", ".join(analysis.missing_keywords[:15]) if analysis.missing_keywords else "None"
        
        kw_data = [
            [Paragraph("<b>Matched Keywords:</b>", bold_style), Paragraph(matched_str, normal_style)],
            [Paragraph("<b>Missing Keywords:</b>", bold_style), Paragraph(missing_str, normal_style)]
        ]
        kw_table = Table(kw_data, colWidths=[120, 420])
        kw_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
            ('PADDING', (0, 0), (-1, -1), 6)
        ]))
        story.append(kw_table)
        story.append(Spacer(1, 10))

    # 4. Detected & Missing Sections
    story.append(Paragraph("4. Resume Sections Status", h1_style))
    sec_data = [
        [Paragraph(f"<b>Detected Sections ({len(analysis.detected_sections)}):</b>", bold_style),
         Paragraph(", ".join(analysis.detected_sections) if analysis.detected_sections else "None", normal_style)],
        [Paragraph(f"<b>Missing Sections ({len(analysis.missing_sections)}):</b>", bold_style),
         Paragraph(", ".join(analysis.missing_sections) if analysis.missing_sections else "None (All standard sections present!)", normal_style)]
    ]
    sec_table = Table(sec_data, colWidths=[140, 400])
    sec_table.setStyle(TableStyle([
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
        ('PADDING', (0, 0), (-1, -1), 6)
    ]))
    story.append(sec_table)
    story.append(Spacer(1, 12))

    # 5. Improvement Suggestions
    story.append(Paragraph("5. Actionable Improvement Recommendations", h1_style))
    if analysis.suggestions:
        sugg_data = []
        for s in analysis.suggestions[:6]:
            cat = s.get('category', 'Important')
            title = s.get('title', '')
            desc = s.get('description', '')
            sugg_data.append([
                Paragraph(f"<b>[{cat}] {title}</b><br/>{desc}", normal_style)
            ])
        sugg_table = Table(sugg_data, colWidths=[540])
        sugg_table.setStyle(TableStyle([
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E5E7EB')),
            ('ROWBACKGROUNDS', (0, 0), (-1, -1), [colors.white, light_bg]),
            ('PADDING', (0, 0), (-1, -1), 6)
        ]))
        story.append(sugg_table)
    else:
        story.append(Paragraph("No critical issues found. Your resume follows ATS guidelines well.", normal_style))
        
    story.append(Spacer(1, 16))
    # Disclaimer footer
    story.append(HRFlowable(width="100%", thickness=0.5, color=gray, spaceAfter=6))
    story.append(Paragraph("<i>Disclaimer: This report provides an estimated ATS compatibility score based on established scanning heuristics and TF-IDF matching. Real corporate ATS setups vary.</i>", subtitle_style))

    # Build PDF
    doc.build(story)
    return output_path
