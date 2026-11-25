from flask import Blueprint, render_template, jsonify
from models import db, ResumeAnalysis

dashboard_bp = Blueprint('dashboard', __name__, url_prefix='/dashboard')

@dashboard_bp.route('/')
def index():
    # Public local analysis history
    analyses = ResumeAnalysis.query.order_by(ResumeAnalysis.analysis_date.desc()).all()
        
    total_analyses = len(analyses)
    latest_score = analyses[0].ats_score if analyses else None
    recent_analyses = analyses[:5]
    
    # Calculate average score if any
    avg_score = round(sum(a.ats_score for a in analyses) / total_analyses, 1) if total_analyses > 0 else None
    
    return render_template(
        'dashboard.html',
        total_analyses=total_analyses,
        latest_score=latest_score,
        avg_score=avg_score,
        recent_analyses=recent_analyses
    )

@dashboard_bp.route('/history')
def history():
    analyses = ResumeAnalysis.query.order_by(ResumeAnalysis.analysis_date.desc()).all()
    return render_template('history.html', analyses=analyses)

@dashboard_bp.route('/analysis/<int:id>')
def view_analysis(id):
    analysis = db.get_or_404(ResumeAnalysis, id)
        
    return render_template(
        'results.html',
        analysis=analysis,
        score_breakdown=analysis.score_breakdown,
        extracted_skills=analysis.extracted_skills,
        matched_keywords=analysis.matched_keywords,
        missing_keywords=analysis.missing_keywords,
        detected_sections=analysis.detected_sections,
        missing_sections=analysis.missing_sections,
        formatting_issues=analysis.formatting_issues,
        suggestions=analysis.suggestions,
        contact_info=analysis.contact_info,
        job_similarity=analysis.job_similarity
    )

@dashboard_bp.route('/analysis/<int:id>', methods=['DELETE'])
def delete_analysis(id):
    analysis = db.get_or_404(ResumeAnalysis, id)
    db.session.delete(analysis)
    db.session.commit()
    return jsonify({'success': True, 'message': 'Analysis record deleted successfully.'})

@dashboard_bp.route('/history/clear', methods=['DELETE', 'POST'])
def clear_history():
    ResumeAnalysis.query.delete()
    db.session.commit()
    return jsonify({'success': True, 'message': 'All analysis history cleared.'})
