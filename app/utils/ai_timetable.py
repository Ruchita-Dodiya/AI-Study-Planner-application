"""
AI-based Smart Timetable Generator
Uses intelligent algorithms to create optimal study schedules
"""
from datetime import datetime

def generate_smart_timetable(subjects, topics, available_hours, preferences):
    """
    Generate a smart timetable based on:
    - Available hours per day
    - Subject priorities
    - Topic deadlines
    - User preferences
    """
    timetable = []
    
    # Priority weights
    priority_weights = {
        'high': 3,
        'medium': 2,
        'low': 1
    }
    
    # Calculate subject priorities based on deadlines and topic priorities
    subject_priorities = {}
    for subject in subjects:
        priority_score = 0
        urgent_topics = 0
        total_topics = 0
        
        for topic in topics:
            if topic.subject_id == subject.id:
                total_topics += 1
                priority_score += priority_weights.get(topic.priority, 1)
                
                # Check if deadline is within 7 days
                if topic.deadline:
                    days_until_deadline = (topic.deadline.date() - datetime.now().date()).days
                    if days_until_deadline <= 7:
                        urgent_topics += 1
                        priority_score += 5
        
        if total_topics > 0:
            subject_priorities[subject.id] = {
                'score': priority_score,
                'urgent_topics': urgent_topics,
                'total_topics': total_topics
            }
        else:
            subject_priorities[subject.id] = {
                'score': 1,
                'urgent_topics': 0,
                'total_topics': 0
            }
    
    # Sort subjects by priority
    sorted_subjects = sorted(
        subjects,
        key=lambda s: subject_priorities[s.id]['score'],
        reverse=True
    )
    
    # Default available hours if not provided
    default_hours = {
        '0': {'start': '09:00', 'end': '17:00'},  # Monday
        '1': {'start': '09:00', 'end': '17:00'},  # Tuesday
        '2': {'start': '09:00', 'end': '17:00'},  # Wednesday
        '3': {'start': '09:00', 'end': '17:00'},  # Thursday
        '4': {'start': '09:00', 'end': '17:00'},  # Friday
        '5': {'start': '10:00', 'end': '14:00'},  # Saturday
        '6': {'start': '10:00', 'end': '14:00'}   # Sunday
    }
    
    available_hours = {**default_hours, **available_hours}
    
    # Session duration in minutes
    session_duration = preferences.get('session_duration', 90)  # Default 90 minutes
    break_duration = preferences.get('break_duration', 15)  # Default 15 minutes
    
    # Distribute subjects across days
    day_index = 0
    for subject in sorted_subjects:
        day_of_week = day_index % 7
        day_key = str(day_of_week)
        
        if day_key in available_hours:
            start_time = available_hours[day_key]['start']
            end_time = available_hours[day_key]['end']
            
            # Calculate session times
            start = parse_time(start_time)
            end = parse_time(end_time)
            
            # Create morning session
            session_start = start
            session_end = add_minutes(session_start, session_duration)
            
            if session_end <= end:
                timetable.append({
                    'day_of_week': day_of_week,
                    'start_time': format_time(session_start),
                    'end_time': format_time(session_end),
                    'subject_id': subject.id
                })
            
            # Create afternoon session if time allows
            afternoon_start = add_minutes(session_end, break_duration)
            afternoon_end = add_minutes(afternoon_start, session_duration)
            
            if afternoon_end <= end:
                timetable.append({
                    'day_of_week': day_of_week,
                    'start_time': format_time(afternoon_start),
                    'end_time': format_time(afternoon_end),
                    'subject_id': subject.id
                })
        
        day_index += 1
    
    # If we have more subjects than days, distribute them more evenly
    if len(subjects) > 7:
        # Add additional sessions for high-priority subjects
        high_priority_subjects = [s for s in sorted_subjects[:3]]
        for subject in high_priority_subjects:
            for day in range(7):
                day_key = str(day)
                if day_key in available_hours:
                    start_time = available_hours[day_key]['start']
                    end_time = available_hours[day_key]['end']
                    
                    start = parse_time(start_time)
                    end = parse_time(end_time)
                    
                    # Find available slot
                    existing_sessions = [t for t in timetable if t['day_of_week'] == day]
                    if len(existing_sessions) < 2:  # Max 2 sessions per day
                        session_start = add_minutes(start, 60)
                        session_end = add_minutes(session_start, session_duration)
                        
                        if session_end <= end:
                            timetable.append({
                                'day_of_week': day,
                                'start_time': format_time(session_start),
                                'end_time': format_time(session_end),
                                'subject_id': subject.id
                            })
                            break
    
    return timetable

def parse_time(time_str):
    """Parse time string (HH:MM) to minutes since midnight"""
    parts = time_str.split(':')
    return int(parts[0]) * 60 + int(parts[1])

def format_time(minutes):
    """Format minutes since midnight to HH:MM string"""
    hours = minutes // 60
    mins = minutes % 60
    return f"{hours:02d}:{mins:02d}"

def add_minutes(time_minutes, minutes_to_add):
    """Add minutes to time"""
    return time_minutes + minutes_to_add
