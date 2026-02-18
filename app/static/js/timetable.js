let timetableData = [];

document.addEventListener('DOMContentLoaded', function() {
    loadTimetable();
    setupGenerateModal();
});

async function loadTimetable() {
    try {
        const data = await apiCall('/timetable/api/get');
        timetableData = data;
        renderTimetable();
    } catch (error) {
        console.error('Error loading timetable:', error);
    }
}

function renderTimetable() {
    const container = document.getElementById('timetable-container');
    if (!container) return;
    
    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const daySlots = {};
    
    // Initialize day slots
    days.forEach((day, index) => {
        daySlots[index] = [];
    });
    
    // Group timetable entries by day
    timetableData.forEach(entry => {
        if (!daySlots[entry.day_of_week]) {
            daySlots[entry.day_of_week] = [];
        }
        daySlots[entry.day_of_week].push(entry);
    });
    
    // Sort entries by start time
    Object.keys(daySlots).forEach(day => {
        daySlots[day].sort((a, b) => a.start_time.localeCompare(b.start_time));
    });
    
    container.innerHTML = `
        <div class="timetable-grid">
            ${days.map((day, index) => `
                <div class="timetable-day">
                    <h3>${day}</h3>
                    <div class="timetable-slots">
                        ${daySlots[index].length > 0 
                            ? daySlots[index].map(entry => `
                                <div class="timetable-slot" style="border-left-color: ${entry.subject_color}">
                                    <div class="slot-time">${entry.start_time} - ${entry.end_time}</div>
                                    <div class="slot-subject">${entry.subject_name}</div>
                                    <button class="btn-icon" onclick="deleteTimetableEntry(${entry.id})" title="Delete">🗑️</button>
                                </div>
                            `).join('')
                            : '<p class="text-muted">No sessions scheduled</p>'
                        }
                    </div>
                </div>
            `).join('')}
        </div>
    `;
}

function setupGenerateModal() {
    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const container = document.getElementById('available-hours');
    
    if (container) {
        container.innerHTML = days.map((day, index) => `
            <div class="available-hour-item">
                <label>${day}</label>
                <div class="time-inputs">
                    <input type="time" id="start-${index}" value="09:00">
                    <span>to</span>
                    <input type="time" id="end-${index}" value="17:00">
                </div>
            </div>
        `).join('');
    }
}

function showGenerateModal() {
    showModal('generate-modal');
}

async function generateTimetable(event) {
    event.preventDefault();
    
    const sessionDuration = parseInt(document.getElementById('session-duration').value);
    const breakDuration = parseInt(document.getElementById('break-duration').value);
    
    const availableHours = {};
    for (let i = 0; i < 7; i++) {
        const start = document.getElementById(`start-${i}`).value;
        const end = document.getElementById(`end-${i}`).value;
        availableHours[i] = { start, end };
    }
    
    try {
        const result = await apiCall('/timetable/api/generate', {
            method: 'POST',
            body: JSON.stringify({
                available_hours: availableHours,
                preferences: {
                    session_duration: sessionDuration,
                    break_duration: breakDuration
                }
            })
        });
        
        closeModal('generate-modal');
        showNotification('Timetable generated successfully!', 'success');
        loadTimetable();
    } catch (error) {
        console.error('Error generating timetable:', error);
    }
}

async function saveTimetable() {
    try {
        await apiCall('/timetable/api/save', {
            method: 'POST',
            body: JSON.stringify({ timetable: timetableData })
        });
        
        showNotification('Timetable saved successfully!', 'success');
    } catch (error) {
        console.error('Error saving timetable:', error);
    }
}

async function deleteTimetableEntry(id) {
    if (!confirm('Are you sure you want to delete this timetable entry?')) {
        return;
    }
    
    try {
        await apiCall(`/timetable/api/delete/${id}`, {
            method: 'DELETE'
        });
        
        showNotification('Timetable entry deleted!', 'success');
        loadTimetable();
    } catch (error) {
        console.error('Error deleting timetable entry:', error);
    }
}
