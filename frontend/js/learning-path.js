/**
 * Learning Path Module — Renders the personalized learning path
 * as an interactive horizontal stepper/timeline.
 */

/**
 * Render the learning path from recommendation data.
 * @param {Array} learningPath - Ordered list of course steps
 */
function renderLearningPath(learningPath) {
    const container = document.getElementById('learning-path-container');
    
    if (!learningPath || learningPath.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">🗺️</div>
                <h3>No learning path yet</h3>
                <p>Get recommendations first to see your personalized learning path.</p>
            </div>
        `;
        return;
    }
    
    const pathHTML = learningPath.map((step, index) => {
        const diffClass = `difficulty-${step.difficulty}`;
        const confidencePercent = Math.round((step.confidence || 0) * 100);
        const isFirst = index === 0;
        const isLast = index === learningPath.length - 1;
        
        return `
            <div class="path-step" style="animation: fadeIn 0.4s ease ${index * 0.1}s both;">
                <div class="path-node">
                    <div class="path-marker" style="${isFirst ? '' : ''}">${index + 1}</div>
                    <div class="path-card">
                        <h4>${escapeHtml(step.title)}</h4>
                        <div class="path-meta">
                            <span class="difficulty-badge ${diffClass}" style="display: inline-block; margin-bottom: 4px;">${step.difficulty}</span><br>
                            <span>📂 ${step.category}</span><br>
                            <span>⏱️ ${step.duration_hours}h</span><br>
                            <span>🎯 ${confidencePercent}% match</span>
                        </div>
                    </div>
                </div>
                ${!isLast ? '<div class="path-connector"></div>' : ''}
            </div>
        `;
    }).join('');
    
    container.innerHTML = `<div class="learning-path">${pathHTML}</div>`;
}

/**
 * Load learning path data.
 * Uses data from the recommendations if available,
 * otherwise fetches fresh data.
 */
async function loadLearningPath() {
    if (recommendationsData && recommendationsData.learning_path) {
        renderLearningPath(recommendationsData.learning_path);
    } else {
        // Fetch fresh recommendations
        const data = await loadRecommendations();
        if (data && data.learning_path) {
            renderLearningPath(data.learning_path);
        }
    }
}
