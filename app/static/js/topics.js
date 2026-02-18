let editingTopicId = null;

document.addEventListener('DOMContentLoaded', function() {
    // Topics functionality is handled inline in the template
});

function showAddTopicModal() {
    editingTopicId = null;
    document.getElementById('topic-modal-title').textContent = 'Add Topic';
    document.getElementById('topic-form').reset();
    document.getElementById('topic-id').value = '';
    document.getElementById('topic-priority').value = 'medium';
    showModal('topic-modal');
}

function editTopic(topicId) {
    editingTopicId = topicId;
    document.getElementById('topic-modal-title').textContent = 'Edit Topic';
    
    // Get topic data from DOM
    const topicItem = document.querySelector(`[data-topic-id="${topicId}"]`);
    if (topicItem) {
        const topicName = topicItem.querySelector('h3').textContent;
        const priority = topicItem.querySelector('.priority-badge').textContent.toLowerCase();
        
        document.getElementById('topic-id').value = topicId;
        document.getElementById('topic-name').value = topicName;
        document.getElementById('topic-priority').value = priority;
        
        // Get other fields if available
        const descriptionEl = topicItem.querySelector('.topic-description');
        if (descriptionEl) {
            document.getElementById('topic-description').value = descriptionEl.textContent.trim();
        }
        
        showModal('topic-modal');
    }
}

async function saveTopic(event) {
    event.preventDefault();
    
    const topicId = document.getElementById('topic-id').value;
    const name = document.getElementById('topic-name').value;
    const description = document.getElementById('topic-description').value;
    const deadline = document.getElementById('topic-deadline').value;
    const priority = document.getElementById('topic-priority').value;
    
    const url = topicId 
        ? `/subjects/topics/${topicId}/update`
        : `/subjects/${subjectId}/topics`;
    
    const method = topicId ? 'PUT' : 'POST';
    
    try {
        await apiCall(url, {
            method: method,
            body: JSON.stringify({
                name,
                description,
                deadline: deadline ? new Date(deadline).toISOString() : null,
                priority
            })
        });
        
        closeModal('topic-modal');
        showNotification('Topic saved successfully!', 'success');
        location.reload();
    } catch (error) {
        console.error('Error saving topic:', error);
    }
}

async function toggleTopicComplete(topicId, completed) {
    try {
        await apiCall(`/subjects/topics/${topicId}/update`, {
            method: 'PUT',
            body: JSON.stringify({ completed })
        });
        
        showNotification(completed ? 'Topic marked as complete!' : 'Topic marked as incomplete', 'success');
        location.reload();
    } catch (error) {
        console.error('Error updating topic:', error);
        location.reload();
    }
}

async function deleteTopic(topicId) {
    if (!confirm('Are you sure you want to delete this topic?')) {
        return;
    }
    
    try {
        await apiCall(`/subjects/topics/${topicId}/delete`, {
            method: 'DELETE'
        });
        
        showNotification('Topic deleted successfully!', 'success');
        location.reload();
    } catch (error) {
        console.error('Error deleting topic:', error);
    }
}
