from flask import Blueprint, render_template, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Subject, Topic, StudySession
from datetime import datetime, date, timedelta
from sqlalchemy import func

progress_bp = Blueprint('progress', __name__)

@progress_bp.route('/')
@login_required
def index():
    return render_template('progress/index.html')

@progress_bp.route('/api/overview')
@login_required
def get_overview():
    """Get overall progress overview"""
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    
    total_subjects = len(subjects)
    total_topics = sum(len(s.topics) for s in subjects)
    completed_topics = sum(len([t for t in s.topics if t.completed]) for s in subjects)
    
    # Calculate total study time
    total_study_time = db.session.query(func.sum(StudySession.duration)).filter(
        StudySession.user_id == current_user.id
    ).scalar() or 0
    
    # Study time this week
    week_start = date.today() - timedelta(days=date.today().weekday())
    week_study_time = db.session.query(func.sum(StudySession.duration)).filter(
        StudySession.user_id == current_user.id,
        StudySession.date >= week_start
    ).scalar() or 0
    
    # Study time this month
    month_start = date.today().replace(day=1)
    month_study_time = db.session.query(func.sum(StudySession.duration)).filter(
        StudySession.user_id == current_user.id,
        StudySession.date >= month_start
    ).scalar() or 0
    
    completion_percentage = 0
    if total_topics > 0:
        completion_percentage = round((completed_topics / total_topics) * 100, 1)
    
    return jsonify({
        'total_subjects': total_subjects,
        'total_topics': total_topics,
        'completed_topics': completed_topics,
        'completion_percentage': completion_percentage,
        'total_study_time_hours': round(total_study_time / 60, 1),
        'week_study_time_hours': round(week_study_time / 60, 1),
        'month_study_time_hours': round(month_study_time / 60, 1)
    })

@progress_bp.route('/api/subject-wise')
@login_required
def get_subject_wise():
    """Get subject-wise progress data"""
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    
    data = []
    for subject in subjects:
        total_topics = len(subject.topics)
        completed_topics = len([t for t in subject.topics if t.completed])
        study_time = subject.get_total_study_time()
        
        data.append({
            'subject': subject.name,
            'color': subject.color,
            'total_topics': total_topics,
            'completed_topics': completed_topics,
            'completion_percentage': subject.get_completion_percentage(),
            'study_time_hours': round(study_time / 60, 1),
            'study_time_minutes': study_time
        })
    
    return jsonify(data)

@progress_bp.route('/api/timeline')
@login_required
def get_timeline():
    """Get study time timeline (last 30 days)"""
    end_date = date.today()
    start_date = end_date - timedelta(days=30)
    
    sessions = StudySession.query.filter(
        StudySession.user_id == current_user.id,
        StudySession.date >= start_date,
        StudySession.date <= end_date
    ).all()
    
    # Group by date
    daily_data = {}
    current_date = start_date
    while current_date <= end_date:
        daily_data[current_date.isoformat()] = {
            'date': current_date.isoformat(),
            'total_minutes': 0
        }
        current_date += timedelta(days=1)
    
    for session in sessions:
        date_key = session.date.isoformat()
        if date_key in daily_data:
            daily_data[date_key]['total_minutes'] += session.duration
    
    return jsonify(list(daily_data.values()))

@progress_bp.route('/api/sessions', methods=['POST'])
@login_required
def create_session():
    """Create a new study session"""
    data = request.get_json()
    
    subject_id = data.get('subject_id')
    session_date = data.get('date')
    start_time = data.get('start_time')
    end_time = data.get('end_time')
    notes = data.get('notes', '')
    
    if not all([subject_id, session_date, start_time, end_time]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Verify subject belongs to user
    subject = Subject.query.get(subject_id)
    if not subject or subject.user_id != current_user.id:
        return jsonify({'error': 'Invalid subject'}), 400
    
    # Parse dates and times
    try:
        date_obj = datetime.strptime(session_date, '%Y-%m-%d').date()
        start_time_obj = datetime.strptime(start_time, '%H:%M').time()
        end_time_obj = datetime.strptime(end_time, '%H:%M').time()
    except:
        return jsonify({'error': 'Invalid date or time format'}), 400
    
    # Calculate duration
    start_datetime = datetime.combine(date_obj, start_time_obj)
    end_datetime = datetime.combine(date_obj, end_time_obj)
    duration = int((end_datetime - start_datetime).total_seconds() / 60)
    
    if duration <= 0:
        return jsonify({'error': 'End time must be after start time'}), 400
    
    session = StudySession(
        user_id=current_user.id,
        subject_id=subject_id,
        date=date_obj,
        start_time=start_time_obj,
        end_time=end_time_obj,
        duration=duration,
        notes=notes
    )
    
    db.session.add(session)
    db.session.commit()
    
    return jsonify({
        'id': session.id,
        'message': 'Study session created successfully'
    }), 201
