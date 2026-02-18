from flask import Blueprint, render_template, request, jsonify, flash, redirect, url_for
from flask_login import login_required, current_user
from app import db
from app.models import Subject, Topic
from datetime import datetime

subjects_bp = Blueprint('subjects', __name__)

@subjects_bp.route('/')
@login_required
def index():
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    return render_template('subjects/index.html', subjects=subjects)

@subjects_bp.route('/api/all')
@login_required
def get_all():
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    return jsonify([{
        'id': s.id,
        'name': s.name,
        'color': s.color,
        'topics_count': len(s.topics),
        'completed_topics': len([t for t in s.topics if t.completed]),
        'completion_percentage': s.get_completion_percentage(),
        'total_study_time': s.get_total_study_time()
    } for s in subjects])

@subjects_bp.route('/create', methods=['POST'])
@login_required
def create():
    data = request.get_json()
    name = data.get('name')
    color = data.get('color', '#007bff')
    
    if not name:
        return jsonify({'error': 'Subject name is required'}), 400
    
    subject = Subject(user_id=current_user.id, name=name, color=color)
    db.session.add(subject)
    db.session.commit()
    
    return jsonify({
        'id': subject.id,
        'name': subject.name,
        'color': subject.color
    }), 201

@subjects_bp.route('/<int:subject_id>')
@login_required
def detail(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if subject.user_id != current_user.id:
        flash('Access denied.', 'error')
        return redirect(url_for('subjects.index'))
    
    topics = Topic.query.filter_by(subject_id=subject_id).order_by(Topic.priority.desc(), Topic.deadline).all()
    return render_template('subjects/detail.html', subject=subject, topics=topics)

@subjects_bp.route('/<int:subject_id>/update', methods=['PUT'])
@login_required
def update(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if subject.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    if 'name' in data:
        subject.name = data['name']
    if 'color' in data:
        subject.color = data['color']
    
    db.session.commit()
    return jsonify({'message': 'Subject updated successfully'})

@subjects_bp.route('/<int:subject_id>/delete', methods=['DELETE'])
@login_required
def delete(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if subject.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    db.session.delete(subject)
    db.session.commit()
    return jsonify({'message': 'Subject deleted successfully'})

# Topic routes
@subjects_bp.route('/<int:subject_id>/topics', methods=['POST'])
@login_required
def create_topic(subject_id):
    subject = Subject.query.get_or_404(subject_id)
    if subject.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    name = data.get('name')
    description = data.get('description', '')
    deadline_str = data.get('deadline')
    priority = data.get('priority', 'medium')
    
    if not name:
        return jsonify({'error': 'Topic name is required'}), 400
    
    deadline = None
    if deadline_str:
        try:
            deadline = datetime.fromisoformat(deadline_str.replace('Z', '+00:00'))
        except:
            pass
    
    topic = Topic(
        subject_id=subject_id,
        name=name,
        description=description,
        deadline=deadline,
        priority=priority
    )
    db.session.add(topic)
    db.session.commit()
    
    return jsonify({
        'id': topic.id,
        'name': topic.name,
        'description': topic.description,
        'deadline': topic.deadline.isoformat() if topic.deadline else None,
        'priority': topic.priority,
        'completed': topic.completed
    }), 201

@subjects_bp.route('/topics/<int:topic_id>/update', methods=['PUT'])
@login_required
def update_topic(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    if topic.subject.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    data = request.get_json()
    if 'name' in data:
        topic.name = data['name']
    if 'description' in data:
        topic.description = data['description']
    if 'deadline' in data:
        deadline_str = data['deadline']
        if deadline_str:
            try:
                topic.deadline = datetime.fromisoformat(deadline_str.replace('Z', '+00:00'))
            except:
                pass
        else:
            topic.deadline = None
    if 'priority' in data:
        topic.priority = data['priority']
    if 'completed' in data:
        topic.completed = data['completed']
        if data['completed']:
            topic.completed_at = datetime.utcnow()
        else:
            topic.completed_at = None
    
    db.session.commit()
    return jsonify({'message': 'Topic updated successfully'})

@subjects_bp.route('/topics/<int:topic_id>/delete', methods=['DELETE'])
@login_required
def delete_topic(topic_id):
    topic = Topic.query.get_or_404(topic_id)
    if topic.subject.user_id != current_user.id:
        return jsonify({'error': 'Access denied'}), 403
    
    db.session.delete(topic)
    db.session.commit()
    return jsonify({'message': 'Topic deleted successfully'})
