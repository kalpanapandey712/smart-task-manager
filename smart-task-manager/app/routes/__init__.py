from flask import Blueprint, render_template
from flask_login import login_required

# Create main blueprint for page routes
main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Landing page"""
    from flask_login import current_user
    if current_user.is_authenticated:
        return render_template('dashboard.html', user=current_user)
    return render_template('index.html')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Main dashboard page"""
    from flask_login import current_user
    return render_template('dashboard.html', user=current_user)