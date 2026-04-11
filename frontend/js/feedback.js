/**
 * Feedback Module — Handles like/dislike buttons, star ratings, and feedback submission.
 */

let currentFeedbackCourseId = null;

/**
 * Handle like button click on a course card.
 */
async function handleLike(courseId, button) {
    try {
        await API.post('/api/submit-feedback', {
            course_id: courseId,
            liked: true,
            rating: 4
        });
        
        // Update UI
        button.classList.add('liked');
        const dislikeBtn = button.parentElement.querySelector('.dislike-btn');
        if (dislikeBtn) dislikeBtn.classList.remove('disliked');
        
        showToast('👍 Feedback saved! Recommendations will improve.', 'success');
    } catch (error) {
        showToast('Failed to submit feedback', 'error');
    }
}

/**
 * Handle dislike button click on a course card.
 */
async function handleDislike(courseId, button) {
    try {
        await API.post('/api/submit-feedback', {
            course_id: courseId,
            liked: false,
            rating: 2
        });
        
        // Update UI
        button.classList.add('disliked');
        const likeBtn = button.parentElement.querySelector('.like-btn');
        if (likeBtn) likeBtn.classList.remove('liked');
        
        showToast('👎 Feedback saved! We\'ll suggest better courses.', 'success');
    } catch (error) {
        showToast('Failed to submit feedback', 'error');
    }
}

/**
 * Open detailed feedback modal for a course.
 */
function openFeedbackModal(courseId, courseTitle) {
    currentFeedbackCourseId = courseId;
    document.getElementById('modal-course-title').textContent = courseTitle;
    document.getElementById('feedback-comment').value = '';
    document.getElementById('star3').checked = true; // Default to 3 stars
    document.getElementById('feedback-modal').classList.add('active');
}

/**
 * Close the feedback modal.
 */
function closeFeedbackModal() {
    document.getElementById('feedback-modal').classList.remove('active');
    currentFeedbackCourseId = null;
}

/**
 * Submit feedback from the modal (star rating + comment).
 */
async function submitModalFeedback() {
    if (!currentFeedbackCourseId) return;
    
    const selectedStar = document.querySelector('#star-rating input:checked');
    const rating = selectedStar ? parseInt(selectedStar.value) : 3;
    const comment = document.getElementById('feedback-comment').value.trim();
    
    const submitBtn = document.getElementById('submit-feedback-btn');
    submitBtn.classList.add('btn-loading');
    
    try {
        await API.post('/api/submit-feedback', {
            course_id: currentFeedbackCourseId,
            rating: rating,
            liked: rating >= 3,
            comment: comment
        });
        
        showToast(`⭐ Rated ${rating}/5 — recommendations will adapt!`, 'success');
        closeFeedbackModal();
    } catch (error) {
        showToast('Failed to submit feedback', 'error');
    } finally {
        submitBtn.classList.remove('btn-loading');
    }
}

/**
 * Log a course view activity.
 */
async function logCourseView(courseId) {
    try {
        await API.post('/api/update-progress', {
            course_id: courseId,
            action: 'view',
            time_spent_minutes: Math.floor(Math.random() * 20) + 5
        });
    } catch (error) {
        console.error('Failed to log view:', error);
    }
}

/**
 * Show a toast notification.
 */
function showToast(message, type = 'info') {
    const container = document.getElementById('toast-container');
    const toast = document.createElement('div');
    toast.className = `toast toast-${type}`;
    toast.textContent = message;
    container.appendChild(toast);
    
    setTimeout(() => {
        toast.style.opacity = '0';
        toast.style.transform = 'translateX(50px)';
        toast.style.transition = 'all 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 3500);
}

// Close modal on overlay click
document.getElementById('feedback-modal')?.addEventListener('click', (e) => {
    if (e.target === e.currentTarget) {
        closeFeedbackModal();
    }
});
