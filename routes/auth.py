from flask import Blueprint, redirect, url_for

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

@auth_bp.route('/login')
@auth_bp.route('/register')
@auth_bp.route('/guest')
def redirect_to_analyze():
    """Authentication has been removed. Direct access provided directly to resume analyzer."""
    return redirect(url_for('resume.analyze'))

@auth_bp.route('/logout')
def logout_redirect():
    return redirect(url_for('index'))
