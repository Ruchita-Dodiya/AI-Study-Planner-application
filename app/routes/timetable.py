from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Subject, Topic, Timetable, StudySession
from datetime import datetime, timedelta, time
from app.utils.ai_timetable import generate_smart_timetable

timetable_bp = Blueprint('timetable', __name__)

@timetable_bp.route('/')
@login_required
def index():
    return render_template('timetable/index.html')

@timetable_bp.route('/api/get')
@login_required
def get_timetable():
    """Get current timetable"""
    timetable = Timetable.query.filter_by(user_id=current_user.id).all()
    return jsonify([{
        'id': t.id,
        'day_of_week': t.day_of_week,
        'start_time': t.start_time.strftime('%H:%M'),
        'end_time': t.end_time.strftime('%H:%M'),
        'subject_id': t.subject_id,
        'subject_name': t.subject.name,
        'subject_color': t.subject.color
    } for t in timetable])

@timetable_bp.route('/api/generate', methods=['POST'])
@login_required
def generate():
    """Generate AI-based smart timetable"""
    data = request.get_json()
    available_hours = data.get('available_hours', {})
    preferences = data.get('preferences', {})
    
    # Get all subjects and topics
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    topics = Topic.query.join(Subject).filter(
        Subject.user_id == current_user.id,
        Topic.completed == False
    ).all()
    
    # Generate timetable using AI algorithm
    generated_timetable = generate_smart_timetable(
        subjects, topics, available_hours, preferences
    )
    
    # Clear existing timetable
    Timetable.query.filter_by(user_id=current_user.id).delete()
    
    # Save new timetable
    for entry in generated_timetable:
        timetable = Timetable(
            user_id=current_user.id,
            day_of_week=entry['day_of_week'],
            start_time=datetime.strptime(entry['start_time'], '%H:%M').time(),
            end_time=datetime.strptime(entry['end_time'], '%H:%M').time(),
            subject_id=entry['subject_id']
        )
        db.session.add(timetable)
    
    db.session.commit()
    
    return jsonify({
        'message': 'Timetable generated successfully',
        'timetable': generated_timetable
    })

@timetable_bp.route('/api/save', methods=['POST'])
@login_required
def save():
    """Save manual timetable entry"""
    data = request.get_json()
    
    # Clear existing timetable
    Timetable.query.filter_by(user_id=current_user.id).delete()
    
    # Save new entries
    for entry in data.get('timetable', []):
        timetable = Timetable(
            user_id=current_user.id,
            day_of_week=entry['day_of_week'],
            start_time=datetime.strptime(entry['start_time'], '%H:%M').time(),
            end_time=datetime.strptime(entry['end_time'], '%H:%M').time(),
            subject_id=entry['subject_id']
        )
        db.session.add(timetable)
    
    db.session.commit()
    return jsonify({'message': 'Timetable saved successfully'})

@timetable_bp.route('/api/delete/<int:timetable_id>', methods=['DELETE'])
@login_required
def delete(timetable_id):
    timetable = Timetable.query.get_or_404(timetable_id)
    if timetable.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    db.session.delete(timetable)
    db.session.commit()
    return jsonify({'message': 'Timetable entry deleted successfully'})
