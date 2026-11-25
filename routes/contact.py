import re
from flask import Blueprint, render_template, request, flash, redirect, url_for
from models import db, ContactMessage

contact_bp = Blueprint('contact', __name__, url_prefix='/contact')

@contact_bp.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        subject = request.form.get('subject', '').strip()
        message = request.form.get('message', '').strip()
        
        errors = []
        if not name or len(name) < 2:
            errors.append("Please provide your full name.")
        if not email or not re.match(r'^[\w\.-]+@[\w\.-]+\.\w+$', email):
            errors.append("Please provide a valid email address.")
        if not subject or len(subject) < 3:
            errors.append("Please provide a subject for your inquiry.")
        if not message or len(message) < 10:
            errors.append("Message must be at least 10 characters long.")
            
        if errors:
            for err in errors:
                flash(err, 'danger')
            return render_template('contact.html', name=name, email=email, subject=subject, message=message)
            
        msg = ContactMessage(
            name=name,
            email=email,
            subject=subject,
            message=message
        )
        db.session.add(msg)
        db.session.commit()
        
        flash("Thank you for contacting us! Your message has been saved in our system and our team will review it shortly.", "success")
        return redirect(url_for('contact.index'))
        
    return render_template('contact.html')
