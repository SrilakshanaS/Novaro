/**
 * Recommendations Module — Fetches and renders personalized course recommendations.
 */

let recommendationsData = null;

/**
 * Load and render recommendations from the ML engine.
 */
async function loadRecommendations() {
    const grid = document.getElementById('recommendations-grid');
    const confidenceMsg = document.getElementById('rec-confidence-msg');
    
    grid.innerHTML = '<div class="loading-spinner"><div class="spinner"></div></div>';
    
    try {
        const data = await API.get('/api/get-recommendations');
        recommendationsData = data;
        
        // Update confidence message
        const avgConf = Math.round((data.confidence_avg || 0) * 100);
        confidenceMsg.textContent = `AI confidence: ${avgConf}% · ${data.recommended_courses.length} courses recommended based on your learning profile`;
        
        if (!data.recommended_courses || data.recommended_courses.length === 0) {
            grid.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">🔍</div>
                    <h3>No recommendations yet</h3>
                    <p>Start exploring courses to get personalized suggestions!</p>
                </div>
            `;
            return data;
        }
        
        grid.innerHTML = data.recommended_courses.map(course => renderCourseCard(course, true)).join('');
        
        return data;
    } catch (error) {
        grid.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">⚠️</div>
                <h3>Failed to load recommendations</h3>
                <p>${error.message}</p>
            </div>
        `;
        return null;
    }
}

/**
 * Refresh recommendations (re-run ML pipeline).
 */
async function refreshRecommendations() {
    showToast('🔄 Refreshing recommendations...', 'info');
    await loadRecommendations();
    showToast('✅ Recommendations updated!', 'success');
}

/**
 * Render a single course card.
 * @param {object} course - Course data with optional confidence/reason
 * @param {boolean} showConfidence - Whether to show the confidence badge
 * @returns {string} HTML string
 */
function renderCourseCard(course, showConfidence = false) {
    const categoryClass = getCategoryClass(course.category);
    const difficultyClass = `difficulty-${course.difficulty}`;
    const confidencePercent = Math.round((course.confidence || 0) * 100);
    const confidenceLevel = confidencePercent >= 75 ? 'high' : confidencePercent >= 50 ? 'medium' : 'low';
    
    return `
        <div class="course-card" onclick="logCourseView('${course.id}')">
            <div class="card-header">
                <span class="category-badge ${categoryClass}">${course.category}</span>
                ${showConfidence ? `
                    <span class="confidence-badge ${confidenceLevel}">
                        🎯 ${confidencePercent}%
                    </span>
                ` : ''}
            </div>
            <h3>${escapeHtml(course.title)}</h3>
            <p class="description">${escapeHtml(course.description)}</p>
            ${course.reason ? `<div class="reason">💡 ${escapeHtml(course.reason)}</div>` : ''}
            <div class="course-meta">
                <span class="difficulty-badge ${difficultyClass}">${course.difficulty}</span>
                <span>⏱️ ${course.duration_hours}h</span>
                <span>📦 ${course.modules ? course.modules.length : 0} modules</span>
            </div>
            <div class="card-actions">
                <button class="btn btn-primary btn-sm" onclick="event.stopPropagation(); openFeedbackModal('${course.id}', '${escapeHtml(course.title)}')">
                    ⭐ Rate
                </button>
                <div class="feedback-actions">
                    <button class="btn-icon like-btn" onclick="event.stopPropagation(); handleLike('${course.id}', this)" title="I like this">👍</button>
                    <button class="btn-icon dislike-btn" onclick="event.stopPropagation(); handleDislike('${course.id}', this)" title="Not for me">👎</button>
                </div>
            </div>
        </div>
    `;
}

/**
 * Load and render all courses.
 */
async function loadAllCourses() {
    const grid = document.getElementById('all-courses-grid');
    
    try {
        const data = await API.get('/api/courses');
        
        if (!data.courses || data.courses.length === 0) {
            grid.innerHTML = '<div class="empty-state"><p>No courses available</p></div>';
            return;
        }
        
        grid.innerHTML = data.courses.map(course => renderCourseCard(course, false)).join('');
    } catch (error) {
        grid.innerHTML = `<div class="empty-state"><p>Failed to load courses</p></div>`;
    }
}

/**
 * Get CSS class for a course category.
 */
function getCategoryClass(category) {
    const map = {
        'Programming': 'badge-programming',
        'Data Science': 'badge-data-science',
        'Mathematics': 'badge-mathematics',
        'Design': 'badge-design',
        'Business': 'badge-business',
    };
    return map[category] || 'badge-programming';
}

/**
 * Escape HTML to prevent XSS.
 */
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
