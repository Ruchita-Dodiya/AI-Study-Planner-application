document.addEventListener('DOMContentLoaded', function() {
    loadSubjects();
});

async function loadSubjects() {
    try {
        const subjects = await apiCall('/subjects/api/all');
        const container = document.getElementById('subjects-grid');
        
        if (container) {
            if (subjects.length === 0) {
                container.innerHTML = '<p class="text-muted">No subjects added yet. Create your first subject to get started!</p>';
            } else {
                container.innerHTML = subjects.map(subject => `
                    <a href="/subjects/${subject.id}" class="subject-card" style="border-left-color: ${subject.color}">
                        <h3>${subject.name}</h3>
                        <p>${subject.topics_count} topics</p>
                        <div class="progress-bar" style="margin-top: 1rem;">
                            <div class="progress-fill" style="width: ${subject.completion_percentage}%; background-color: ${subject.color}"></div>
                        </div>
                        <small style="color: var(--text-secondary);">${subject.completion_percentage}% complete</small>
                    </a>
                `).join('');
            }
        }
    } catch (error) {
        console.error('Error loading subjects:', error);
    }
}

function showAddSubjectModal() {
    showModal('add-subject-modal');
    document.getElementById('add-subject-form').reset();
    document.getElementById('subject-color').value = '#007bff';
}

async function addSubject(event) {
    event.preventDefault();
    
    const name = document.getElementById('subject-name').value;
    const color = document.getElementById('subject-color').value;
    
    try {
        await apiCall('/subjects/create', {
            method: 'POST',
            body: JSON.stringify({ name, color })
        });
        
        closeModal('add-subject-modal');
        showNotification('Subject added successfully!', 'success');
        loadSubjects();
    } catch (error) {
        console.error('Error adding subject:', error);
    }
}
