from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Topic, Subject
from datetime import datetime, timedelta

notifications_bp = Blueprint('notifications', __name__)

@notifications_bp.route('/api/reminders')
@login_required
def get_reminders():
    """Get reminder notifications for upcoming deadlines"""
    now = datetime.utcnow()
    
    # Get topics with deadlines in the next 7 days
    upcoming_deadlines = Topic.query.join(Subject).filter(
        Subject.user_id == current_user.id,
        Topic.deadline >= now,
        Topic.deadline <= now + timedelta(days=7),
        Topic.completed == False
    ).order_by(Topic.deadline).all()
    
    # Get overdue topics
    overdue_topics = Topic.query.join(Subject).filter(
        Subject.user_id == current_user.id,
        Topic.deadline < now,
        Topic.completed == False
    ).order_by(Topic.deadline).all()
    
    reminders = []
    
    # Add overdue reminders
    for topic in overdue_topics:
        days_overdue = (now - topic.deadline).days
        reminders.append({
            'id': topic.id,
            'type': 'overdue',
            'message': f"{topic.name} ({topic.subject.name}) is {days_overdue} day(s) overdue",
            'topic': topic.name,
            'subject': topic.subject.name,
            'deadline': topic.deadline.isoformat(),
            'priority': topic.priority
        })
    
    # Add upcoming reminders
    for topic in upcoming_deadlines:
        days_until = (topic.deadline - now).days
        reminders.append({
            'id': topic.id,
            'type': 'upcoming',
            'message': f"{topic.name} ({topic.subject.name}) deadline in {days_until} day(s)",
            'topic': topic.name,
            'subject': topic.subject.name,
            'deadline': topic.deadline.isoformat(),
            'priority': topic.priority
        })
    
    return jsonify({
        'reminders': reminders,
        'count': len(reminders)
    })
