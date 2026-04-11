/**
 * API Client — Centralized HTTP client for AI Smart Study.
 * Handles JWT token injection, error handling, and base URL config.
 */
const API = {
    BASE_URL: window.location.origin,
    
    /**
     * Get the JWT token from localStorage.
     */
    getToken() {
        return localStorage.getItem('access_token');
    },
    
    /**
     * Set the JWT token in localStorage.
     */
    setToken(token) {
        localStorage.setItem('access_token', token);
    },
    
    /**
     * Store user data in localStorage.
     */
    setUser(user) {
        localStorage.setItem('user', JSON.stringify(user));
    },
    
    /**
     * Get user data from localStorage.
     */
    getUser() {
        const data = localStorage.getItem('user');
        return data ? JSON.parse(data) : null;
    },
    
    /**
     * Clear all auth data and redirect to login.
     */
    logout() {
        localStorage.removeItem('access_token');
        localStorage.removeItem('user');
        window.location.href = '/';
    },
    
    /**
     * Check if user is authenticated.
     */
    isAuthenticated() {
        return !!this.getToken();
    },
    
    /**
     * Make an authenticated API request.
     * Automatically includes JWT header and handles errors.
     * 
     * @param {string} endpoint - API endpoint (e.g., '/api/profile')
     * @param {object} options - Fetch options (method, body, etc.)
     * @returns {Promise<object>} Parsed JSON response
     */
    async request(endpoint, options = {}) {
        const url = `${this.BASE_URL}${endpoint}`;
        const token = this.getToken();
        
        const headers = {
            'Content-Type': 'application/json',
            ...options.headers,
        };
        
        if (token) {
            headers['Authorization'] = `Bearer ${token}`;
        }
        
        try {
            const response = await fetch(url, {
                ...options,
                headers,
                body: options.body ? JSON.stringify(options.body) : undefined,
            });
            
            const data = await response.json();
            
            if (!response.ok) {
                // Handle 401 — token expired
                if (response.status === 401) {
                    this.logout();
                    return;
                }
                throw new Error(data.error || `Request failed (${response.status})`);
            }
            
            return data;
        } catch (error) {
            console.error(`API Error [${endpoint}]:`, error.message);
            throw error;
        }
    },
    
    // ── Convenience Methods ──
    
    async get(endpoint) {
        return this.request(endpoint, { method: 'GET' });
    },
    
    async post(endpoint, body) {
        return this.request(endpoint, { method: 'POST', body });
    },
    
    async put(endpoint, body) {
        return this.request(endpoint, { method: 'PUT', body });
    }
};
