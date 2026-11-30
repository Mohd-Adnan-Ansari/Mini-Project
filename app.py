
import os
from flask import Flask, render_template
from flask_cors import CORS

from config import Config
from models import db
from routes.auth import auth_bp
from routes.dashboard import dashboard_bp
from routes.resume import resume_bp
from routes.contact import contact_bp

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)
    
    # Initialize extensions
    CORS(app)
    db.init_app(app)
    
    # Ensure upload and reports directories exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['REPORT_FOLDER'], exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'instance'), exist_ok=True)
    
    # Register Blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(resume_bp)
    app.register_blueprint(contact_bp)
    
    # Public routes
    @app.route('/')
    def index():
        return render_template('index.html')
        
    @app.route('/about')
    def about():
        return render_template('about.html')

    # Custom Jinja Template Filters
    @app.template_filter('format_ist')
    def format_ist_filter(dt, fmt='%B %d, %Y at %I:%M %p'):
        if not dt:
            return ""
        if getattr(dt, 'tzinfo', None) is None:
            from datetime import timezone
            dt = dt.replace(tzinfo=timezone.utc)
        from zoneinfo import ZoneInfo
        return dt.astimezone(ZoneInfo('Asia/Kolkata')).strftime(fmt)
        
    # Error Handlers
    @app.errorhandler(404)
    def not_found_error(error):
        return render_template('base.html', error_code=404, error_message="Page Not Found"), 404
        
    @app.errorhandler(413)
    def request_entity_too_large(error):
        return render_template('base.html', error_code=413, error_message="Uploaded file exceeds the maximum 10MB limit"), 413
        
    @app.errorhandler(500)
    def internal_error(error):
        db.session.rollback()
        return render_template('base.html', error_code=500, error_message="Internal Server Error"), 500
        
    # Create DB tables inside app context
    with app.app_context():
        db.create_all()
        
    return app

app = create_app()

if __name__ == '__main__':
    app.run(host='127.0.0.1', port=5000, debug=True)
