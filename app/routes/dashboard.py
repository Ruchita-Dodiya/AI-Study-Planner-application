from flask import Blueprint, render_template, jsonify, request
from flask_login import login_required, current_user
from app import db
from app.models import Subject, Topic, StudySession, Timetable
from datetime import datetime, timedelta, date
from sqlalchemy import func, and_

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@login_required
def index():
    return render_template('dashboard/index.html')

@dashboard_bp.route('/api/daily')
@login_required
def get_daily_data():
    selected_date = request.args.get('date', date.today().isoformat())
    try:
        selected_date = datetime.strptime(selected_date, '%Y-%m-%d').date()
    except:
        selected_date = date.today()
    
    # Get study sessions for the day
    sessions = StudySession.query.filter_by(
        user_id=current_user.id,
        date=selected_date
    ).all()
    
    # Get timetable for the day
    day_of_week = selected_date.weekday()
    timetable = Timetable.query.filter_by(
        user_id=current_user.id,
        day_of_week=day_of_week
    ).all()
    
    # Get upcoming deadlines
    upcoming_deadlines = Topic.query.join(Subject).filter(
        and_(
            Subject.user_id == current_user.id,
            Topic.deadline >= datetime.utcnow(),
            Topic.completed == False
        )
    ).order_by(Topic.deadline).limit(5).all()
    
    return jsonify({
        'sessions': [{
            'id': s.id,
            'subject': s.subject.name,
            'subject_color': s.subject.color,
            'start_time': s.start_time.strftime('%H:%M'),
            'end_time': s.end_time.strftime('%H:%M'),
            'duration': s.duration,
            'notes': s.notes
        } for s in sessions],
        'timetable': [{
            'id': t.id,
            'subject': t.subject.name,
            'subject_color': t.subject.color,
            'start_time': t.start_time.strftime('%H:%M'),
            'end_time': t.end_time.strftime('%H:%M')
        } for t in timetable],
        'deadlines': [{
            'id': d.id,
            'topic': d.name,
            'subject': d.subject.name,
            'deadline': d.deadline.isoformat() if d.deadline else None,
            'priority': d.priority,
            'is_overdue': d.is_overdue()
        } for d in upcoming_deadlines]
    })

@dashboard_bp.route('/api/weekly')
@login_required
def get_weekly_data():
    start_date = request.args.get('start_date', date.today().isoformat())
    try:
        start_date = datetime.strptime(start_date, '%Y-%m-%d').date()
    except:
        start_date = date.today()
    
    # Get start of week (Monday)
    days_since_monday = start_date.weekday()
    week_start = start_date - timedelta(days=days_since_monday)
    week_end = week_start + timedelta(days=6)
    
    # Get all sessions for the week
    sessions = StudySession.query.filter(
        and_(
            StudySession.user_id == current_user.id,
            StudySession.date >= week_start,
            StudySession.date <= week_end
        )
    ).all()
    
    # Group by day
    daily_data = {}
    for i in range(7):
        day = week_start + timedelta(days=i)
        daily_data[day.isoformat()] = {
            'date': day.isoformat(),
            'total_minutes': 0,
            'sessions': []
        }
    
    for session in sessions:
        day_key = session.date.isoformat()
        if day_key in daily_data:
            daily_data[day_key]['total_minutes'] += session.duration
            daily_data[day_key]['sessions'].append({
                'subject': session.subject.name,
                'duration': session.duration
            })
    
    return jsonify({
        'week_start': week_start.isoformat(),
        'week_end': week_end.isoformat(),
        'daily_data': list(daily_data.values())
    })

@dashboard_bp.route('/api/monthly')
@login_required
def get_monthly_data():
    year = int(request.args.get('year', date.today().year))
    month = int(request.args.get('month', date.today().month))
    
    # Get start and end of month
    month_start = date(year, month, 1)
    if month == 12:
        month_end = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        month_end = date(year, month + 1, 1) - timedelta(days=1)
    
    # Get all sessions for the month
    sessions = StudySession.query.filter(
        and_(
            StudySession.user_id == current_user.id,
            StudySession.date >= month_start,
            StudySession.date <= month_end
        )
    ).all()
    
    # Group by subject
    subject_data = {}
    total_minutes = 0
    
    for session in sessions:
        subject_name = session.subject.name
        if subject_name not in subject_data:
            subject_data[subject_name] = {
                'name': subject_name,
                'color': session.subject.color,
                'total_minutes': 0,
                'sessions_count': 0
            }
        subject_data[subject_name]['total_minutes'] += session.duration
        subject_data[subject_name]['sessions_count'] += 1
        total_minutes += session.duration
    
    return jsonify({
        'year': year,
        'month': month,
        'subject_data': list(subject_data.values()),
        'total_minutes': total_minutes,
        'total_hours': round(total_minutes / 60, 1)
    })

@dashboard_bp.route('/api/user/theme', methods=['POST'])
@login_required
def update_theme():
    data = request.get_json()
    theme = data.get('theme', 'light')
    
    if theme in ['light', 'dark']:
        current_user.theme = theme
        db.session.commit()
        return jsonify({'message': 'Theme updated successfully'})
    
    return jsonify({'error': 'Invalid theme'}), 400
