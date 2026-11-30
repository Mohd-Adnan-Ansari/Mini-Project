import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash

IST = ZoneInfo('Asia/Kolkata')

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Guest & Demo session distinction flags
    is_guest = db.Column(db.Boolean, default=False, nullable=False)
    is_demo = db.Column(db.Boolean, default=False, nullable=False)
    
    def set_password(self, password):
        if not password:
            raise ValueError("Password cannot be empty")
        self.password_hash = generate_password_hash(password)
        
    def check_password(self, password):
        if not self.password_hash or not password:
            return False
        try:
            return check_password_hash(self.password_hash, password)
        except Exception:
            return False
        
    def __repr__(self):
        return f'<User {self.username}>'


class ResumeAnalysis(db.Model):
    __tablename__ = 'resume_analyses'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, nullable=True, index=True)
    filename = db.Column(db.String(255), nullable=False)
    analysis_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), index=True)
    ats_score = db.Column(db.Float, nullable=False)
    
    # JSON-encoded text fields for rich analysis results
    score_breakdown_raw = db.Column(db.Text, nullable=False)
    extracted_skills_raw = db.Column(db.Text, nullable=True)
    matched_keywords_raw = db.Column(db.Text, nullable=True)
    missing_keywords_raw = db.Column(db.Text, nullable=True)
    detected_sections_raw = db.Column(db.Text, nullable=True)
    missing_sections_raw = db.Column(db.Text, nullable=True)
    formatting_issues_raw = db.Column(db.Text, nullable=True)
    suggestions_raw = db.Column(db.Text, nullable=True)
    contact_info_raw = db.Column(db.Text, nullable=True)
    
    # Job description comparison fields
    job_similarity = db.Column(db.Float, nullable=True)
    job_description = db.Column(db.Text, nullable=True)
    resume_text = db.Column(db.Text, nullable=True)

    # Convenience properties for automatic JSON deserialization
    @property
    def score_breakdown(self):
        return json.loads(self.score_breakdown_raw) if self.score_breakdown_raw else {}

    @score_breakdown.setter
    def score_breakdown(self, value):
        self.score_breakdown_raw = json.dumps(value)

    @property
    def extracted_skills(self):
        return json.loads(self.extracted_skills_raw) if self.extracted_skills_raw else []

    @extracted_skills.setter
    def extracted_skills(self, value):
        self.extracted_skills_raw = json.dumps(value)

    @property
    def matched_keywords(self):
        return json.loads(self.matched_keywords_raw) if self.matched_keywords_raw else []

    @matched_keywords.setter
    def matched_keywords(self, value):
        self.matched_keywords_raw = json.dumps(value)

    @property
    def missing_keywords(self):
        return json.loads(self.missing_keywords_raw) if self.missing_keywords_raw else []

    @missing_keywords.setter
    def missing_keywords(self, value):
        self.missing_keywords_raw = json.dumps(value)

    @property
    def detected_sections(self):
        return json.loads(self.detected_sections_raw) if self.detected_sections_raw else []

    @detected_sections.setter
    def detected_sections(self, value):
        self.detected_sections_raw = json.dumps(value)

    @property
    def missing_sections(self):
        return json.loads(self.missing_sections_raw) if self.missing_sections_raw else []

    @missing_sections.setter
    def missing_sections(self, value):
        self.missing_sections_raw = json.dumps(value)

    @property
    def formatting_issues(self):
        return json.loads(self.formatting_issues_raw) if self.formatting_issues_raw else []

    @formatting_issues.setter
    def formatting_issues(self, value):
        self.formatting_issues_raw = json.dumps(value)

    @property
    def suggestions(self):
        return json.loads(self.suggestions_raw) if self.suggestions_raw else []

    @suggestions.setter
    def suggestions(self, value):
        self.suggestions_raw = json.dumps(value)

    @property
    def contact_info(self):
        return json.loads(self.contact_info_raw) if self.contact_info_raw else {}

    @contact_info.setter
    def contact_info(self, value):
        self.contact_info_raw = json.dumps(value)

    @property
    def analysis_date_ist(self):
        """Returns analysis_date converted to Indian Standard Time (Asia/Kolkata)."""
        if not self.analysis_date:
            return datetime.now(IST)
        dt = self.analysis_date
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(IST)

    @property
    def analysis_date_iso(self):
        """Returns UTC ISO 8601 string for reliable frontend JavaScript parsing."""
        if not self.analysis_date:
            return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
        dt = self.analysis_date
        if dt.tzinfo is None:
            dt_utc = dt.replace(tzinfo=timezone.utc)
        else:
            dt_utc = dt.astimezone(timezone.utc)
        return dt_utc.strftime('%Y-%m-%dT%H:%M:%SZ')

    def __repr__(self):
        return f'<ResumeAnalysis {self.id} User:{self.user_id} Score:{self.ats_score}>'


class ContactMessage(db.Model):
    __tablename__ = 'contact_messages'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    subject = db.Column(db.String(200), nullable=False)
    message = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    def __repr__(self):
        return f'<ContactMessage {self.id} from {self.name}>'
