let subjectChart, timelineChart;

document.addEventListener('DOMContentLoaded', function() {
    loadOverview();
    loadSubjectWiseData();
    loadTimelineData();
    loadSubjectsForSession();
});

async function loadOverview() {
    try {
        const data = await apiCall('/progress/api/overview');
        const container = document.getElementById('overview-stats');
        
        if (container) {
            container.innerHTML = `
                <div class="stat-card">
                    <div class="stat-value">${data.total_subjects}</div>
                    <div class="stat-label">Subjects</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.total_topics}</div>
                    <div class="stat-label">Topics</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.completed_topics}</div>
                    <div class="stat-label">Completed</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.completion_percentage}%</div>
                    <div class="stat-label">Completion Rate</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.total_study_time_hours}h</div>
                    <div class="stat-label">Total Study Time</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.week_study_time_hours}h</div>
                    <div class="stat-label">This Week</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">${data.month_study_time_hours}h</div>
                    <div class="stat-label">This Month</div>
                </div>
            `;
        }
    } catch (error) {
        console.error('Error loading overview:', error);
    }
}

async function loadSubjectWiseData() {
    try {
        const data = await apiCall('/progress/api/subject-wise');
        const ctx = document.getElementById('subject-chart');
        
        if (ctx && subjectChart) {
            subjectChart.destroy();
        }
        
        if (ctx && data.length > 0) {
            subjectChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: data.map(s => s.subject),
                    datasets: [{
                        label: 'Study Time (hours)',
                        data: data.map(s => s.study_time_hours),
                        backgroundColor: data.map(s => s.color),
                        borderColor: data.map(s => s.color),
                        borderWidth: 1
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
    } catch (error) {
        console.error('Error loading subject-wise data:', error);
    }
}

async function loadTimelineData() {
    try {
        const data = await apiCall('/progress/api/timeline');
        const ctx = document.getElementById('timeline-chart');
        
        if (ctx && timelineChart) {
            timelineChart.destroy();
        }
        
        if (ctx && data.length > 0) {
            const labels = data.map(d => {
                const date = new Date(d.date);
                return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' });
            });
            const studyTime = data.map(d => d.total_minutes);
            
            timelineChart = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Study Time (minutes)',
                        data: studyTime,
                        borderColor: 'rgba(0, 123, 255, 1)',
                        backgroundColor: 'rgba(0, 123, 255, 0.1)',
                        tension: 0.4,
                        fill: true
                    }]
                },
                options: {
                    responsive: true,
                    scales: {
                        y: {
                            beginAtZero: true
                        }
                    }
                }
            });
        }
    } catch (error) {
        console.error('Error loading timeline data:', error);
    }
}

async function loadSubjectsForSession() {
    try {
        const subjects = await apiCall('/subjects/api/all');
        const select = document.getElementById('session-subject');
        
        if (select) {
            select.innerHTML = '<option value="">Select a subject</option>' +
                subjects.map(s => `<option value="${s.id}">${s.name}</option>`).join('');
        }
    } catch (error) {
        console.error('Error loading subjects:', error);
    }
}

async function logSession(event) {
    event.preventDefault();
    
    const subjectId = document.getElementById('session-subject').value;
    const date = document.getElementById('session-date').value;
    const startTime = document.getElementById('session-start').value;
    const endTime = document.getElementById('session-end').value;
    const notes = document.getElementById('session-notes').value;
    
    try {
        await apiCall('/progress/api/sessions', {
            method: 'POST',
            body: JSON.stringify({
                subject_id: parseInt(subjectId),
                date,
                start_time: startTime,
                end_time: endTime,
                notes
            })
        });
        
        showNotification('Study session logged successfully!', 'success');
        document.getElementById('session-form').reset();
        document.getElementById('session-date').value = new Date().toISOString().split('T')[0];
        
        // Reload data
        loadOverview();
        loadSubjectWiseData();
        loadTimelineData();
    } catch (error) {
        console.error('Error logging session:', error);
    }
}
