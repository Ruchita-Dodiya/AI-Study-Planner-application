from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
import os

db = SQLAlchemy()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('DATABASE_URL', 'sqlite:///study_planner.db')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    @login_manager.user_loader
    def load_user(user_id):
        from app.models import User
        return User.query.get(int(user_id))
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.subjects import subjects_bp
    from app.routes.timetable import timetable_bp
    from app.routes.progress import progress_bp
    from app.routes.export import export_bp
    from app.routes.notifications import notifications_bp
    
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(dashboard_bp)
    app.register_blueprint(subjects_bp, url_prefix='/subjects')
    app.register_blueprint(timetable_bp, url_prefix='/timetable')
    app.register_blueprint(progress_bp, url_prefix='/progress')
    app.register_blueprint(export_bp, url_prefix='/export')
    app.register_blueprint(notifications_bp, url_prefix='/notifications')
    
    # Create tables
    with app.app_context():
        db.create_all()
    
    return app
