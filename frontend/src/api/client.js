import axios from 'axios';

const API_BASE = '/api';

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Repository endpoints
export const addRepo = (url) => api.post('/repos', { url });
export const listRepos = () => api.get('/repos');
export const getRepo = (id) => api.get(`/repos/${id}`);
export const deleteRepo = (id) => api.delete(`/repos/${id}`);

// Chat endpoint
export const sendChat = (question, repoId, mode = 'general') =>
  api.post('/chat', { question, repo_id: repoId, mode });

// Health endpoint
export const healthCheck = () => api.get('/health');

export default api;
