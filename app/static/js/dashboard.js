let dailyChart, weeklyChart, monthlyChart;

document.addEventListener('DOMContentLoaded', function() {
    initializeTabs();
    loadDailyView();
    setupDateNavigation();
});

function initializeTabs() {
    const tabButtons = document.querySelectorAll('.tab-btn');
    tabButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const view = this.dataset.view;
            switchView(view);
        });
    });
}

function switchView(view) {
    // Update tab buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.view === view);
    });
    
    // Update view content
    document.querySelectorAll('.view-content').forEach(content => {
        content.classList.remove('active');
    });
    
    const activeView = document.getElementById(`${view}-view`);
    if (activeView) {
        activeView.classList.add('active');
        
        // Load data for the view
        if (view === 'daily') {
            loadDailyView();
        } else if (view === 'weekly') {
            loadWeeklyView();
        } else if (view === 'monthly') {
            loadMonthlyView();
        }
    }
}

function setupDateNavigation() {
    const prevDay = document.getElementById('prev-day');
    const nextDay = document.getElementById('next-day');
    const dateInput = document.getElementById('selected-date');
    
    if (prevDay) {
        prevDay.addEventListener('click', () => {
            const date = new Date(dateInput.value);
            date.setDate(date.getDate() - 1);
            dateInput.value = date.toISOString().split('T')[0];
            loadDailyView();
        });
    }
    
    if (nextDay) {
        nextDay.addEventListener('click', () => {
            const date = new Date(dateInput.value);
            date.setDate(date.getDate() + 1);
            dateInput.value = date.toISOString().split('T')[0];
            loadDailyView();
        });
    }
    
    if (dateInput) {
        dateInput.addEventListener('change', loadDailyView);
    }
}

async function loadDailyView() {
    const dateInput = document.getElementById('selected-date');
    const date = dateInput ? dateInput.value : new Date().toISOString().split('T')[0];
    
    try {
        const data = await apiCall(`/api/daily?date=${date}`);
        
        // Render sessions
        const sessionsContainer = document.getElementById('daily-sessions');
        if (sessionsContainer) {
            if (data.sessions.length === 0) {
                sessionsContainer.innerHTML = '<p class="text-muted">No study sessions logged for this day.</p>';
            } else {
                sessionsContainer.innerHTML = data.sessions.map(session => `
                    <div class="session-item" style="border-left: 4px solid ${session.subject_color}">
                        <div class="session-time">${session.start_time} - ${session.end_time}</div>
                        <div class="session-subject">${session.subject}</div>
                        <div class="session-duration">${session.duration} minutes</div>
                    </div>
                `).join('');
            }
        }
        
        // Render timetable
        const timetableContainer = document.getElementById('daily-timetable');
        if (timetableContainer) {
            if (data.timetable.length === 0) {
                timetableContainer.innerHTML = '<p class="text-muted">No timetable entries for this day.</p>';
            } else {
                timetableContainer.innerHTML = data.timetable.map(entry => `
                    <div class="timetable-item" style="border-left: 4px solid ${entry.subject_color}">
                        <div class="timetable-time">${entry.start_time} - ${entry.end_time}</div>
                        <div class="timetable-subject">${entry.subject_name}</div>
                    </div>
                `).join('');
            }
        }
        
        // Render deadlines
        const deadlinesContainer = document.getElementById('upcoming-deadlines');
        if (deadlinesContainer) {
            if (data.deadlines.length === 0) {
                deadlinesContainer.innerHTML = '<p class="text-muted">No upcoming deadlines.</p>';
            } else {
                deadlinesContainer.innerHTML = data.deadlines.map(deadline => {
                    const deadlineDate = new Date(deadline.deadline);
                    const isOverdue = deadline.is_overdue;
                    return `
                        <div class="deadline-item ${isOverdue ? 'overdue' : ''}">
                            <div class="deadline-topic">${deadline.topic}</div>
                            <div class="deadline-subject">${deadline.subject}</div>
                            <div class="deadline-date">${formatDate(deadline.deadline)}</div>
                        </div>
                    `;
                }).join('');
            }
        }
    } catch (error) {
        console.error('Error loading daily view:', error);
    }
}

async function loadWeeklyView() {
    const weekRange = document.getElementById('week-range');
    const prevWeek = document.getElementById('prev-week');
    const nextWeek = document.getElementById('next-week');
    
    let currentDate = new Date();
    
    function updateWeek() {
        const startOfWeek = new Date(currentDate);
        startOfWeek.setDate(currentDate.getDate() - currentDate.getDay() + 1);
        const endOfWeek = new Date(startOfWeek);
        endOfWeek.setDate(startOfWeek.getDate() + 6);
        
        if (weekRange) {
            weekRange.textContent = `${startOfWeek.toLocaleDateString()} - ${endOfWeek.toLocaleDateString()}`;
        }
        
        loadWeeklyData(startOfWeek.toISOString().split('T')[0]);
    }
    
    if (prevWeek) {
        prevWeek.addEventListener('click', () => {
            currentDate.setDate(currentDate.getDate() - 7);
            updateWeek();
        });
    }
    
    if (nextWeek) {
        nextWeek.addEventListener('click', () => {
            currentDate.setDate(currentDate.getDate() + 7);
            updateWeek();
        });
    }
    
    updateWeek();
}

async function loadWeeklyData(startDate) {
    try {
        const data = await apiCall(`/api/weekly?start_date=${startDate}`);
        
        const ctx = document.getElementById('weekly-chart');
        if (ctx && weeklyChart) {
            weeklyChart.destroy();
        }
        
        if (ctx) {
            const labels = data.daily_data.map(d => {
                const date = new Date(d.date);
                return date.toLocaleDateString('en-US', { weekday: 'short' });
            });
            const studyTime = data.daily_data.map(d => d.total_minutes);
            
            weeklyChart = new Chart(ctx, {
                type: 'bar',
                data: {
                    labels: labels,
                    datasets: [{
                        label: 'Study Time (minutes)',
                        data: studyTime,
                        backgroundColor: 'rgba(0, 123, 255, 0.6)',
                        borderColor: 'rgba(0, 123, 255, 1)',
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
        console.error('Error loading weekly view:', error);
    }
}

async function loadMonthlyView() {
    const monthName = document.getElementById('month-name');
    const prevMonth = document.getElementById('prev-month');
    const nextMonth = document.getElementById('next-month');
    
    let currentDate = new Date();
    
    function updateMonth() {
        const year = currentDate.getFullYear();
        const month = currentDate.getMonth() + 1;
        
        if (monthName) {
            monthName.textContent = currentDate.toLocaleDateString('en-US', { month: 'long', year: 'numeric' });
        }
        
        loadMonthlyData(year, month);
    }
    
    if (prevMonth) {
        prevMonth.addEventListener('click', () => {
            currentDate.setMonth(currentDate.getMonth() - 1);
            updateMonth();
        });
    }
    
    if (nextMonth) {
        nextMonth.addEventListener('click', () => {
            currentDate.setMonth(currentDate.getMonth() + 1);
            updateMonth();
        });
    }
    
    updateMonth();
}

async function loadMonthlyData(year, month) {
    try {
        const data = await apiCall(`/api/monthly?year=${year}&month=${month}`);
        
        const ctx = document.getElementById('monthly-chart');
        if (ctx && monthlyChart) {
            monthlyChart.destroy();
        }
        
        if (ctx) {
            const labels = data.subject_data.map(s => s.name);
            const studyTime = data.subject_data.map(s => s.total_minutes);
            const colors = data.subject_data.map(s => s.color);
            
            monthlyChart = new Chart(ctx, {
                type: 'doughnut',
                data: {
                    labels: labels,
                    datasets: [{
                        data: studyTime,
                        backgroundColor: colors,
                        borderWidth: 2,
                        borderColor: '#fff'
                    }]
                },
                options: {
                    responsive: true,
                    plugins: {
                        legend: {
                            position: 'right'
                        }
                    }
                }
            });
        }
    } catch (error) {
        console.error('Error loading monthly view:', error);
    }
}
