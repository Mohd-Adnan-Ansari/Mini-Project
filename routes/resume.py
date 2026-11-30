import os
import uuid
from datetime import datetime, timezone
from flask import (
    Blueprint, render_template, request, redirect, url_for,
    flash, current_app, send_file
)
from werkzeug.utils import secure_filename

from models import db, ResumeAnalysis
from services.resume_parser import parse_resume
from services.section_detector import detect_sections
from services.skill_extractor import extract_skills
from services.job_matcher import match_job_description
from services.ats_scorer import calculate_ats_score
from services.suggestion_engine import generate_suggestions
from services.pdf_report import generate_pdf_report

resume_bp = Blueprint('resume', __name__, url_prefix='/resume')

def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']

@resume_bp.route('/analyze', methods=['GET', 'POST'])
def analyze():
    if request.method == 'GET':
        return render_template('analyze.html')
        
    # File validation
    if 'resume' not in request.files:
        flash("No file was uploaded.", "danger")
        return redirect(request.url)
        
    file = request.files['resume']
    if file.filename == '':
        flash("No file selected. Please choose a PDF or DOCX resume.", "danger")
        return redirect(request.url)
        
    if not allowed_file(file.filename):
        flash("Invalid file format. Only PDF and DOCX files are supported.", "danger")
        return redirect(request.url)
        
    job_description = request.form.get('job_description', '').strip()
    
    # Save file temporarily with unique token
    filename = secure_filename(file.filename)
    unique_prefix = uuid.uuid4().hex[:8]
    upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], f"{unique_prefix}_{filename}")
    file.save(upload_path)
    
    try:
        # 1. Parse resume text & contact info
        parse_result = parse_resume(upload_path)
        
        # Check scanned / image-only PDF
        if parse_result.get('is_scanned'):
            if os.path.exists(upload_path):
                os.remove(upload_path)
            flash("Scanned or image-only PDF detected! The current system does not support OCR for image PDFs. Please upload a text-based PDF or DOCX.", "warning")
            return redirect(request.url)
            
        resume_text = parse_result['raw_text']
        contact_info = parse_result['contact_info']
        
        if not resume_text or len(resume_text.strip()) < 30:
            if os.path.exists(upload_path):
                os.remove(upload_path)
            flash("Could not extract readable text from the uploaded resume. Please ensure the document is not corrupted or password-protected.", "danger")
            return redirect(request.url)
            
        # 2. Section detection
        section_data = detect_sections(resume_text)
        detected_sections = section_data['detected_sections']
        missing_sections = section_data['missing_sections']
        
        # 3. Skill extraction
        skill_data = extract_skills(resume_text)
        extracted_skills = skill_data['extracted_skills']
        skill_categories = skill_data['skill_categories']
        
        # 4. Job description matching
        job_match = match_job_description(resume_text, job_description)
        matched_keywords = job_match.get('matched_keywords', [])
        missing_keywords = job_match.get('missing_keywords', [])
        job_similarity = job_match.get('similarity_score')
        
        # 5. ATS scoring calculation
        ats_result = calculate_ats_score(
            resume_text=resume_text,
            contact_info=contact_info,
            detected_sections=detected_sections,
            missing_sections=missing_sections,
            extracted_skills=extracted_skills,
            skill_categories=skill_categories,
            job_match=job_match
        )
        ats_score = ats_result['total_score']
        score_breakdown = ats_result['score_breakdown']
        formatting_issues = ats_result['formatting_issues']
        
        # 6. Recommendation generation
        suggestions = generate_suggestions(
            contact_info=contact_info,
            detected_sections=detected_sections,
            missing_sections=missing_sections,
            extracted_skills=extracted_skills,
            formatting_issues=formatting_issues,
            ats_score=ats_score,
            score_breakdown=score_breakdown,
            job_match=job_match
        )
        
        # 7. Persist analysis to database (No user_id required)
        analysis = ResumeAnalysis(
            filename=filename,
            analysis_date=datetime.now(timezone.utc),
            ats_score=ats_score,
            job_similarity=job_similarity,
            job_description=job_description if job_description else None,
            resume_text=resume_text[:20000]
        )
        # Use property setters for JSON fields
        analysis.score_breakdown = score_breakdown
        analysis.extracted_skills = extracted_skills
        analysis.matched_keywords = matched_keywords
        analysis.missing_keywords = missing_keywords
        analysis.detected_sections = detected_sections
        analysis.missing_sections = missing_sections
        analysis.formatting_issues = formatting_issues
        analysis.suggestions = suggestions
        analysis.contact_info = contact_info
        
        db.session.add(analysis)
        db.session.commit()
        
        flash("Resume analysis completed successfully!", "success")
        return redirect(url_for('dashboard.view_analysis', id=analysis.id))
        
    except Exception as e:
        flash(f"An error occurred during resume analysis: {str(e)}", "danger")
        return redirect(request.url)
    finally:
        # Clean up temporary uploaded file
        if os.path.exists(upload_path):
            try:
                os.remove(upload_path)
            except OSError:
                pass

@resume_bp.route('/download-report/<int:id>')
def download_report(id):
    analysis = db.get_or_404(ResumeAnalysis, id)
    base_name = os.path.splitext(secure_filename(analysis.filename))[0]
    report_filename = f"ATS_Report_{analysis.id}_{base_name}.pdf"
    report_path = os.path.join(current_app.config['REPORT_FOLDER'], report_filename)
    
    # Generate the PDF report
    generate_pdf_report(analysis, report_path)
    
    return send_file(
        report_path,
        as_attachment=True,
        download_name=report_filename,
        mimetype='application/pdf'
    )
