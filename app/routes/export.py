from flask import Blueprint, send_file, jsonify
from flask_login import login_required, current_user
from app import db
from app.models import Subject, Topic, StudySession, Timetable
from datetime import datetime, date
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from io import BytesIO
import os

export_bp = Blueprint('export', __name__)

@export_bp.route('/pdf')
@login_required
def export_pdf():
    """Export study plan as PDF"""
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    story = []
    styles = getSampleStyleSheet()
    
    # Title
    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#2c3e50'),
        spaceAfter=30,
        alignment=1  # Center
    )
    story.append(Paragraph(f"Study Plan - {current_user.username}", title_style))
    story.append(Spacer(1, 0.2*inch))
    
    # Date
    date_style = ParagraphStyle(
        'DateStyle',
        parent=styles['Normal'],
        fontSize=10,
        textColor=colors.grey,
        alignment=1
    )
    story.append(Paragraph(f"Generated on {datetime.now().strftime('%B %d, %Y')}", date_style))
    story.append(Spacer(1, 0.3*inch))
    
    # Overview Section
    story.append(Paragraph("Overview", styles['Heading2']))
    subjects = Subject.query.filter_by(user_id=current_user.id).all()
    total_topics = sum(len(s.topics) for s in subjects)
    completed_topics = sum(len([t for t in s.topics if t.completed]) for s in subjects)
    
    overview_data = [
        ['Total Subjects', str(len(subjects))],
        ['Total Topics', str(total_topics)],
        ['Completed Topics', str(completed_topics)],
        ['Completion Rate', f"{round((completed_topics/total_topics*100) if total_topics > 0 else 0, 1)}%"]
    ]
    
    overview_table = Table(overview_data, colWidths=[3*inch, 2*inch])
    overview_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#3498db')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 12),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black)
    ]))
    story.append(overview_table)
    story.append(Spacer(1, 0.3*inch))
    
    # Subjects Section
    story.append(Paragraph("Subjects & Topics", styles['Heading2']))
    for subject in subjects:
        story.append(Spacer(1, 0.2*inch))
        story.append(Paragraph(f"<b>{subject.name}</b>", styles['Heading3']))
        
        topics = Topic.query.filter_by(subject_id=subject.id).order_by(Topic.priority.desc(), Topic.deadline).all()
        if topics:
            topic_data = [['Topic', 'Priority', 'Deadline', 'Status']]
            for topic in topics:
                deadline_str = topic.deadline.strftime('%Y-%m-%d') if topic.deadline else 'No deadline'
                status = 'Completed' if topic.completed else 'Pending'
                priority = topic.priority.capitalize()
                topic_data.append([topic.name, priority, deadline_str, status])
            
            topic_table = Table(topic_data, colWidths=[2.5*inch, 1*inch, 1.5*inch, 1*inch])
            topic_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 10),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
            ]))
            story.append(topic_table)
        else:
            story.append(Paragraph("No topics added yet.", styles['Normal']))
    
    story.append(PageBreak())
    
    # Timetable Section
    story.append(Paragraph("Weekly Timetable", styles['Heading2']))
    timetable = Timetable.query.filter_by(user_id=current_user.id).order_by(Timetable.day_of_week, Timetable.start_time).all()
    
    if timetable:
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        timetable_data = [['Day', 'Time', 'Subject']]
        
        for entry in timetable:
            day_name = days[entry.day_of_week]
            time_str = f"{entry.start_time.strftime('%H:%M')} - {entry.end_time.strftime('%H:%M')}"
            timetable_data.append([day_name, time_str, entry.subject.name])
        
        timetable_table = Table(timetable_data, colWidths=[1.5*inch, 2*inch, 2.5*inch])
        timetable_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#27ae60')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey])
        ]))
        story.append(timetable_table)
    else:
        story.append(Paragraph("No timetable generated yet.", styles['Normal']))
    
    # Build PDF
    doc.build(story)
    buffer.seek(0)
    
    filename = f"study_plan_{current_user.username}_{datetime.now().strftime('%Y%m%d')}.pdf"
    return send_file(
        buffer,
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )
