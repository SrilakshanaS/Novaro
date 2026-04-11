/**
 * Progress Module — Initializes Chart.js charts with user analytics data.
 */

// Chart.js global defaults
if (typeof Chart !== 'undefined') {
    Chart.defaults.color = '#94a3b8';
    Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.06)';
    Chart.defaults.font.family = "'Inter', sans-serif";
}

// Store chart instances for cleanup
let chartInstances = {};

/**
 * Destroy an existing chart instance by key.
 */
function destroyChart(key) {
    if (chartInstances[key]) {
        chartInstances[key].destroy();
        chartInstances[key] = null;
    }
}

/**
 * Load overview stats and render stat cards.
 */
async function loadOverviewStats() {
    try {
        const data = await API.get('/api/profile');
        const progress = data.progress;
        const user = data.user;
        
        // Update stat cards
        document.getElementById('stat-courses').textContent = progress.total_courses_viewed || 0;
        const totalHours = Math.round((progress.total_time_minutes || 0) / 60);
        document.getElementById('stat-time').textContent = `${totalHours}h`;
        document.getElementById('stat-score').textContent = `${progress.avg_quiz_score || 0}%`;
        document.getElementById('stat-completed').textContent = progress.courses_completed || 0;
        
        // Update sidebar user info
        document.getElementById('welcome-name').textContent = user.name.split(' ')[0];
        document.getElementById('sidebar-user-name').textContent = user.name;
        document.getElementById('sidebar-user-level').textContent = user.skill_level;
        document.getElementById('user-avatar').textContent = user.name.charAt(0).toUpperCase();
        
        // Render recent activity
        renderRecentActivity(progress.recent_activity || []);
        
        // Render profile section
        renderProfile(user, progress);
        
        return data;
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

/**
 * Load analytics data and render all charts.
 */
async function loadAnalytics() {
    try {
        const data = await API.get('/api/analytics');
        
        renderQuizTrendChart(data.quiz_timeline || []);
        renderTimeCategoryChart(data.category_time || {});
        renderSkillRadar(data.skill_radar || {});
        renderWeeklyChart(data.weekly_activity || {});
        renderCategoryProgress(data);
        renderAchievements(data);
        
    } catch (error) {
        console.error('Failed to load analytics:', error);
    }
}

/**
 * Render the quiz score trend line chart.
 */
function renderQuizTrendChart(quizTimeline) {
    const ctx = document.getElementById('chart-quiz-trend');
    if (!ctx) return;
    
    destroyChart('quizTrend');
    
    if (quizTimeline.length === 0) {
        ctx.parentElement.innerHTML = '<div class="empty-state"><p>No quiz data yet</p></div>';
        return;
    }
    
    const labels = quizTimeline.map(q => q.date);
    const scores = quizTimeline.map(q => q.score);
    
    chartInstances['quizTrend'] = new Chart(ctx, {
        type: 'line',
        data: {
            labels,
            datasets: [{
                label: 'Quiz Score',
                data: scores,
                borderColor: '#6366f1',
                backgroundColor: 'rgba(99, 102, 241, 0.1)',
                borderWidth: 2.5,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: '#6366f1',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4,
                pointHoverRadius: 6,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    borderColor: 'rgba(255,255,255,0.1)',
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 8,
                    callbacks: {
                        label: (ctx) => `Score: ${ctx.parsed.y}%`
                    }
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    grid: { color: 'rgba(255,255,255,0.04)' },
                    ticks: { callback: v => v + '%' }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

/**
 * Render time-per-category doughnut chart.
 */
function renderTimeCategoryChart(categoryTime) {
    const ctx = document.getElementById('chart-time-category');
    if (!ctx) return;
    
    destroyChart('timeCategory');
    
    const categories = Object.keys(categoryTime);
    if (categories.length === 0) {
        ctx.parentElement.innerHTML = '<div class="empty-state"><p>No time data yet</p></div>';
        return;
    }
    
    const colors = ['#6366f1', '#06b6d4', '#8b5cf6', '#ec4899', '#f59e0b'];
    
    chartInstances['timeCategory'] = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: categories,
            datasets: [{
                data: Object.values(categoryTime),
                backgroundColor: colors.slice(0, categories.length),
                borderColor: '#0a0e1a',
                borderWidth: 3,
                hoverOffset: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '65%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        padding: 16,
                        usePointStyle: true,
                        pointStyleWidth: 8,
                        font: { size: 12 }
                    }
                },
                tooltip: {
                    backgroundColor: '#1e293b',
                    titleColor: '#f1f5f9',
                    bodyColor: '#94a3b8',
                    padding: 12,
                    cornerRadius: 8,
                    callbacks: {
                        label: (ctx) => `${ctx.label}: ${ctx.parsed} min`
                    }
                }
            }
        }
    });
}

/**
 * Render skill radar chart.
 */
function renderSkillRadar(skillRadar) {
    const ctx = document.getElementById('chart-skill-radar');
    if (!ctx) return;
    
    destroyChart('skillRadar');
    
    const categories = Object.keys(skillRadar);
    if (categories.length === 0) {
        ctx.parentElement.innerHTML = '<div class="empty-state"><p>Complete quizzes to see your skill profile</p></div>';
        return;
    }
    
    chartInstances['skillRadar'] = new Chart(ctx, {
        type: 'radar',
        data: {
            labels: categories,
            datasets: [{
                label: 'Skill Level',
                data: Object.values(skillRadar),
                backgroundColor: 'rgba(99, 102, 241, 0.15)',
                borderColor: '#6366f1',
                borderWidth: 2,
                pointBackgroundColor: '#6366f1',
                pointBorderColor: '#fff',
                pointBorderWidth: 2,
                pointRadius: 4,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                r: {
                    min: 0,
                    max: 100,
                    grid: { color: 'rgba(255,255,255,0.06)' },
                    angleLines: { color: 'rgba(255,255,255,0.06)' },
                    pointLabels: {
                        font: { size: 11, weight: '500' },
                        color: '#94a3b8'
                    },
                    ticks: {
                        display: false,
                        stepSize: 25
                    }
                }
            }
        }
    });
}

/**
 * Render weekly activity bar chart.
 */
function renderWeeklyChart(weeklyActivity) {
    const ctx = document.getElementById('chart-weekly');
    if (!ctx) return;
    
    destroyChart('weekly');
    
    const days = Object.keys(weeklyActivity).sort();
    const values = days.map(d => weeklyActivity[d]);
    const labels = days.map(d => {
        const date = new Date(d);
        return date.toLocaleDateString('en', { weekday: 'short' });
    });
    
    chartInstances['weekly'] = new Chart(ctx, {
        type: 'bar',
        data: {
            labels,
            datasets: [{
                label: 'Activities',
                data: values,
                backgroundColor: values.map((v, i) => {
                    const gradient = ['#6366f190', '#818cf890', '#a5b4fc90', '#c7d2fe90', '#e0e7ff90', '#6366f190', '#818cf890'];
                    return gradient[i % gradient.length];
                }),
                borderColor: '#6366f1',
                borderWidth: 1,
                borderRadius: 6,
                borderSkipped: false,
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: '#1e293b',
                    padding: 10,
                    cornerRadius: 8,
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(255,255,255,0.04)' },
                    ticks: { stepSize: 1 }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

/**
 * Render recent activity list.
 */
function renderRecentActivity(activities) {
    const list = document.getElementById('activity-list');
    
    if (!activities || activities.length === 0) {
        list.innerHTML = `
            <li class="empty-state">
                <div class="empty-icon">📭</div>
                <p>No recent activity. Start exploring courses!</p>
            </li>
        `;
        return;
    }
    
    list.innerHTML = activities.map(act => {
        const icon = act.action === 'quiz' ? '📝' : act.action === 'complete' ? '✅' : '👁️';
        const iconClass = act.action;
        const scoreHtml = act.quiz_score !== null ? `<span class="activity-score" style="color: ${act.quiz_score >= 70 ? 'var(--accent-success)' : 'var(--accent-warning)'}">${act.quiz_score}%</span>` : '';
        const timeAgo = act.timestamp ? formatTimeAgo(new Date(act.timestamp)) : '';
        
        return `
            <li class="activity-item">
                <div class="activity-icon ${iconClass}">${icon}</div>
                <div class="activity-details">
                    <div class="activity-title">${escapeHtml(act.course_title)}</div>
                    <div class="activity-time">${act.action} · ${act.time_spent_minutes}min · ${timeAgo}</div>
                </div>
                ${scoreHtml}
            </li>
        `;
    }).join('');
}

/**
 * Render category progress list.
 */
function renderCategoryProgress(analyticsData) {
    const container = document.getElementById('category-progress-list');
    const catTime = analyticsData.category_time || {};
    const catScores = analyticsData.skill_radar || {};
    
    const categories = [...new Set([...Object.keys(catTime), ...Object.keys(catScores)])];
    
    if (categories.length === 0) {
        container.innerHTML = '<div class="empty-state"><p>No category data yet</p></div>';
        return;
    }
    
    container.innerHTML = categories.map(cat => {
        const time = catTime[cat] || 0;
        const score = catScores[cat] || 0;
        const barWidth = Math.min(score, 100);
        const barColor = score >= 70 ? 'var(--accent-success)' : score >= 50 ? 'var(--accent-warning)' : 'var(--accent-danger)';
        
        return `
            <div style="padding: 0.75rem 0; border-bottom: 1px solid var(--border-color);">
                <div style="display: flex; justify-content: space-between; margin-bottom: 0.3rem;">
                    <span style="font-size: 0.88rem; font-weight: 500; color: var(--text-primary);">${cat}</span>
                    <span style="font-size: 0.78rem; color: var(--text-muted);">${time}min · ${score}% avg</span>
                </div>
                <div style="height: 6px; background: var(--bg-input); border-radius: 3px; overflow: hidden;">
                    <div style="height: 100%; width: ${barWidth}%; background: ${barColor}; border-radius: 3px; transition: width 1s ease;"></div>
                </div>
            </div>
        `;
    }).join('');
}

/**
 * Render achievement summary.
 */
function renderAchievements(analyticsData) {
    const container = document.getElementById('achievement-summary');
    const quizCount = (analyticsData.quiz_timeline || []).length;
    const categoryCount = Object.keys(analyticsData.skill_radar || {}).length;
    const avgScore = categoryCount > 0
        ? Math.round(Object.values(analyticsData.skill_radar).reduce((a, b) => a + b, 0) / categoryCount)
        : 0;
    
    container.innerHTML = `
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem;">
            <div style="text-align: center; padding: 1rem; background: var(--bg-input); border-radius: var(--radius-sm);">
                <div style="font-size: 2rem;">📝</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: var(--text-primary);">${quizCount}</div>
                <div style="font-size: 0.78rem; color: var(--text-muted);">Quizzes Taken</div>
            </div>
            <div style="text-align: center; padding: 1rem; background: var(--bg-input); border-radius: var(--radius-sm);">
                <div style="font-size: 2rem;">📂</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: var(--text-primary);">${categoryCount}</div>
                <div style="font-size: 0.78rem; color: var(--text-muted);">Categories Explored</div>
            </div>
            <div style="text-align: center; padding: 1rem; background: var(--bg-input); border-radius: var(--radius-sm);">
                <div style="font-size: 2rem;">🎯</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: var(--text-primary);">${avgScore}%</div>
                <div style="font-size: 0.78rem; color: var(--text-muted);">Overall Score</div>
            </div>
            <div style="text-align: center; padding: 1rem; background: var(--bg-input); border-radius: var(--radius-sm);">
                <div style="font-size: 2rem;">${avgScore >= 70 ? '🌟' : avgScore >= 50 ? '📈' : '🚀'}</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: var(--text-primary);">${avgScore >= 70 ? 'Great' : avgScore >= 50 ? 'Good' : 'Rising'}</div>
                <div style="font-size: 0.78rem; color: var(--text-muted);">Performance</div>
            </div>
        </div>
    `;
}

/**
 * Render user profile section.
 */
function renderProfile(user, progress) {
    // Personal info
    document.getElementById('profile-info').innerHTML = `
        <div style="display: flex; align-items: center; gap: 1rem; margin-bottom: 1.5rem;">
            <div class="user-avatar" style="width: 60px; height: 60px; font-size: 1.3rem;">${user.name.charAt(0).toUpperCase()}</div>
            <div>
                <div style="font-size: 1.1rem; font-weight: 600; color: var(--text-primary);">${escapeHtml(user.name)}</div>
                <div style="font-size: 0.85rem; color: var(--text-muted);">${escapeHtml(user.email)}</div>
                <span class="difficulty-badge difficulty-${user.skill_level}" style="margin-top: 4px; display: inline-block;">${user.skill_level}</span>
            </div>
        </div>
    `;
    
    // Goals
    document.getElementById('profile-goals').innerHTML = (user.learning_goals || []).length > 0
        ? user.learning_goals.map(g => `<div class="goal-item">${escapeHtml(g)}</div>`).join('')
        : '<p style="color: var(--text-muted);">No goals set yet</p>';
    
    // Skills
    document.getElementById('profile-skills').innerHTML = (user.skills || []).length > 0
        ? `<div class="tag-list">${user.skills.map(s => `<span class="tag">${escapeHtml(s)}</span>`).join('')}</div>`
        : '<p style="color: var(--text-muted);">No skills added yet</p>';
    
    // Interests
    document.getElementById('profile-interests').innerHTML = (user.interests || []).length > 0
        ? `<div class="tag-list">${user.interests.map(i => `<span class="tag">${escapeHtml(i)}</span>`).join('')}</div>`
        : '<p style="color: var(--text-muted);">No interests added yet</p>';
}

/**
 * Format a date as a relative time string ("2 hours ago").
 */
function formatTimeAgo(date) {
    const seconds = Math.floor((new Date() - date) / 1000);
    
    if (seconds < 60) return 'just now';
    if (seconds < 3600) return `${Math.floor(seconds / 60)}m ago`;
    if (seconds < 86400) return `${Math.floor(seconds / 3600)}h ago`;
    if (seconds < 604800) return `${Math.floor(seconds / 86400)}d ago`;
    return date.toLocaleDateString();
}
