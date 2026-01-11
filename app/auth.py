import os
from flask import Blueprint, redirect, url_for, session, current_app, render_template
from authlib.integrations.flask_client import OAuth
from flask_login import login_user, logout_user, login_required, current_user
from .models import User, db
from . import login_manager

bp = Blueprint('auth', __name__, url_prefix='/auth')
oauth = OAuth()

def get_google_provider():
    if not current_app.extensions.get('oauth_registered'):
        oauth.init_app(current_app)
        oauth.register(
            name='google',
            client_id=os.environ.get('GOOGLE_CLIENT_ID'),
            client_secret=os.environ.get('GOOGLE_CLIENT_SECRET'),
            access_token_url='https://accounts.google.com/o/oauth2/token',
            access_token_params=None,
            authorize_url='https://accounts.google.com/o/oauth2/auth',
            authorize_params=None,
            api_base_url='https://www.googleapis.com/oauth2/v1/',
            client_kwargs={'scope': 'openid email profile'},
        )
        current_app.extensions['oauth_registered'] = True
    return oauth.google

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@bp.route('/login')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    return render_template('login.html')

@bp.route('/login/google')
def google_login():
    google = get_google_provider()
    redirect_uri = url_for('auth.google_callback', _external=True)
    return google.authorize_redirect(redirect_uri)

@bp.route('/login/google/callback')
def google_callback():
    google = get_google_provider()
    token = google.authorize_access_token()
    user_info = google.get('userinfo').json()
    
    # Check if user exists
    user = User.query.filter_by(social_id=user_info['id']).first()
    if not user:
        # Create new user
        user = User(
            social_id=user_info['id'],
            username=user_info['name'],
            email=user_info['email']
        )
        db.session.add(user)
        db.session.commit()
    
    login_user(user)
    return redirect(url_for('main.index'))

@bp.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('main.index'))

@bp.route('/dev_login', methods=['POST'])
def dev_login():
    if not current_app.config['DEBUG']:
        return "Dev Mode Only", 403
    
    # Create or Get Mock User
    user = User.query.filter_by(username='DevUser').first()
    if not user:
        user = User(username='DevUser', email='dev@example.com', social_id='dev_123')
        db.session.add(user)
        db.session.commit()
    
    login_user(user)
    return redirect(url_for('main.index'))
