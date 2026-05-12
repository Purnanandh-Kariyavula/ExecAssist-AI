/**
 * AI Executive Assistant — API Client
 * 
 * Sends X-Virtual-Token header with all requests.
 * Token is set by the login page.
 */

let _virtualToken = '';

export function setToken(token) {
    _virtualToken = token;
}

export function getToken() {
    return _virtualToken;
}

const API_BASE = '/api';

async function request(endpoint, options = {}) {
    const url = `${API_BASE}${endpoint}`;
    const config = {
        headers: {
            'Content-Type': 'application/json',
            ...((_virtualToken) ? { 'X-Virtual-Token': _virtualToken } : {}),
            ...options.headers,
        },
        ...options,
    };

    const response = await fetch(url, config);

    if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: 'An error occurred' }));
        throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
}

export const api = {
    // Transcript
    analyzeTranscript: (transcript) =>
        request('/transcript/analyze', {
            method: 'POST',
            body: JSON.stringify({ transcript }),
        }),

    getHistory: (limit = 20, offset = 0) =>
        request(`/transcript/history?limit=${limit}&offset=${offset}`),

    getMeeting: (id) =>
        request(`/transcript/${id}`),
};

export default api;
