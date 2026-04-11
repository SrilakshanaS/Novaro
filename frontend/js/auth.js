/**
 * Auth Module — Handles login/register form logic.
 */

let isRegisterMode = false;

/**
 * Toggle between login and register mode.
 */
function toggleAuthMode() {
    isRegisterMode = !isRegisterMode;
    
    const title = document.getElementById('auth-title');
    const subtitle = document.getElementById('auth-subtitle');
    const submitBtn = document.getElementById('auth-submit');
    const toggleText = document.getElementById('toggle-text');
    const toggleLink = document.getElementById('toggle-link');
    const registerFields = document.querySelectorAll('.register-fields');
    const errorEl = document.getElementById('auth-error');
    
    // Hide errors
    errorEl.classList.remove('visible');
    
    if (isRegisterMode) {
        title.textContent = 'Create Account';
        subtitle.textContent = 'Start your personalized learning journey';
        submitBtn.textContent = 'Create Account';
        toggleText.textContent = 'Already have an account?';
        toggleLink.textContent = 'Sign In';
        registerFields.forEach(el => el.classList.add('active'));
    } else {
        title.textContent = 'Welcome Back';
        subtitle.textContent = 'Sign in to continue your learning journey';
        submitBtn.textContent = 'Sign In';
        toggleText.textContent = "Don't have an account?";
        toggleLink.textContent = 'Sign Up';
        registerFields.forEach(el => el.classList.remove('active'));
    }
}

/**
 * Parse comma-separated input into an array of trimmed strings.
 */
function parseList(value) {
    if (!value) return [];
    return value.split(',').map(s => s.trim()).filter(s => s.length > 0);
}

/**
 * Show an error message on the auth form.
 */
function showAuthError(message) {
    const errorEl = document.getElementById('auth-error');
    errorEl.textContent = message;
    errorEl.classList.add('visible');
}

/**
 * Handle form submission (login or register).
 */
document.getElementById('auth-form').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const submitBtn = document.getElementById('auth-submit');
    const email = document.getElementById('email').value.trim();
    const password = document.getElementById('password').value;
    
    if (!email || !password) {
        showAuthError('Please fill in all required fields');
        return;
    }
    
    // Show loading state
    submitBtn.classList.add('btn-loading');
    submitBtn.disabled = true;
    
    try {
        if (isRegisterMode) {
            // ── Register ──
            const name = document.getElementById('name').value.trim();
            const skillLevel = document.getElementById('skill-level').value;
            const skills = parseList(document.getElementById('skills').value);
            const interests = parseList(document.getElementById('interests').value);
            const goals = parseList(document.getElementById('goals').value);
            
            if (!name) {
                showAuthError('Please enter your name');
                return;
            }
            
            const data = await API.post('/api/register', {
                name, email, password,
                skills, interests,
                learning_goals: goals,
                skill_level: skillLevel
            });
            
            API.setToken(data.access_token);
            API.setUser(data.user);
            window.location.href = '/onboarding';
            
        } else {
            // ── Login ──
            const data = await API.post('/api/login', { email, password });
            
            API.setToken(data.access_token);
            API.setUser(data.user);
            window.location.href = '/dashboard';
        }
    } catch (error) {
        showAuthError(error.message || 'Authentication failed. Please try again.');
    } finally {
        submitBtn.classList.remove('btn-loading');
        submitBtn.disabled = false;
    }
});

// ── Redirect if already logged in ──
if (API.isAuthenticated() && window.location.pathname === '/') {
    window.location.href = '/dashboard';
}
