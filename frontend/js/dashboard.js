/**
 * Dashboard Module — Main orchestrator for the dashboard page.
 * Handles navigation, section switching, and initial data loading.
 */

// ── Auth Guard ──
if (!API.isAuthenticated()) {
    window.location.href = '/';
}

/**
 * Switch between dashboard sections.
 * @param {string} sectionId - Section identifier (overview, recommendations, etc.)
 */
function switchSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.dashboard-section').forEach(s => s.classList.remove('active'));
    
    // Deactivate all nav links
    document.querySelectorAll('.nav-link').forEach(l => l.classList.remove('active'));
    
    // Show target section
    const section = document.getElementById(`section-${sectionId}`);
    if (section) {
        section.classList.add('active');
    }
    
    // Activate nav link
    const navLink = document.querySelector(`.nav-link[data-section="${sectionId}"]`);
    if (navLink) {
        navLink.classList.add('active');
    }
    
    // Lazy-load section data
    loadSectionData(sectionId);
}

/**
 * Lazy-load data for a section when it becomes active.
 */
const loadedSections = new Set();

async function loadSectionData(sectionId) {
    // Only load once per section (unless forced)
    if (loadedSections.has(sectionId)) return;
    loadedSections.add(sectionId);
    
    switch (sectionId) {
        case 'recommendations':
            const recData = await loadRecommendations();
            // Also populate learning path with the same data
            if (recData && recData.learning_path) {
                renderLearningPath(recData.learning_path);
                loadedSections.add('learning-path');
            }
            break;
        case 'learning-path':
            await loadLearningPath();
            break;
        case 'progress':
            await loadAnalytics();
            break;
        case 'courses':
            await loadAllCourses();
            break;
        case 'profile':
            // Already loaded with overview
            break;
    }
}

/**
 * Logout the user.
 */
function logout() {
    API.logout();
}

/**
 * Initialize the dashboard on page load.
 */
async function initDashboard() {
    try {
        // Load overview data first (stats, profile, recent activity)
        await loadOverviewStats();
        
        // Load analytics for overview charts
        await loadAnalytics();
        
        // Mark overview as loaded
        loadedSections.add('overview');
        loadedSections.add('profile');
        
    } catch (error) {
        console.error('Dashboard initialization error:', error);
        
        // If auth error, redirect to login
        if (error.message && error.message.includes('401')) {
            API.logout();
        }
    }
}

// ── Initialize on page load ──
document.addEventListener('DOMContentLoaded', initDashboard);
