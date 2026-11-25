import os

basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'ats-resume-checker-dev-secret-key-team-33'
    
    # SQLite Database URI - Ensures reliable absolute path regardless of working directory
    db_url = os.environ.get('DATABASE_URL')
    if db_url and db_url.startswith('sqlite:///') and not os.path.isabs(db_url.replace('sqlite:///', '')):
        rel_path = db_url.replace('sqlite:///', '')
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(basedir, rel_path)}"
    elif db_url:
        SQLALCHEMY_DATABASE_URI = db_url
    else:
        SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'instance', 'ats_checker.db')
        
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload and Report folders
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')
    REPORT_FOLDER = os.path.join(basedir, 'reports')
    
    # 10 MB maximum upload size
    MAX_CONTENT_LENGTH = 10 * 1024 * 1024
    
    ALLOWED_EXTENSIONS = {'pdf', 'docx'}
    
    # Demo Mode: Allows unrestricted demonstration login for college presentations
    # Default is True in local development; set DEMO_MODE=False or FLASK_ENV=production in production.
    DEMO_MODE = os.environ.get('DEMO_MODE', 'True').lower() in ('true', '1', 't')
