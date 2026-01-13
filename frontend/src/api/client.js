import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Interceptor to add token to requests
apiClient.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);

// ==================== AUTHENTICATION ====================
export const authAPI = {
  signup: (email, password) =>
    apiClient.post('/api/auth/signup', { email, password }),
  
  login: (email, password) =>
    apiClient.post('/api/auth/login', { email, password }),
};

// ==================== PATIENT ====================
export const patientAPI = {
  getProfile: () => apiClient.get('/api/patient/me'),
  
  updateProfile: (data) => apiClient.put('/api/patient/me', data),
  
  getVitals: (limit = 50) => apiClient.get('/api/patient/vitals', { params: { limit } }),
  
  getAvailableConsultants: () => apiClient.get('/api/patient/available-consultants'),
  
  requestConnection: (consultantId) =>
    apiClient.post(`/api/patient/request-connection/${consultantId}`),
  
  getConnections: () => apiClient.get('/api/patient/connections'),
  
  getActiveConnection: () => apiClient.get('/api/patient/active-connection'),
  
  askAI: (data) => apiClient.post('/api/patient/ask-ai', data),
};

// ==================== CONSULTANT ====================
export const consultantAPI = {
  getProfile: () => apiClient.get('/api/consultant/me'),
  
  updateProfile: (data) => apiClient.put('/api/consultant/me', data),
  
  getPendingRequests: () => apiClient.get('/api/consultant/pending-requests'),
  
  acceptConnection: (connectionId) =>
    apiClient.post(`/api/consultant/accept-connection/${connectionId}`),
  
  rejectConnection: (connectionId) =>
    apiClient.post(`/api/consultant/reject-connection/${connectionId}`),
  
  getConnections: () => apiClient.get('/api/consultant/connections'),
  
  getPatientProfile: (connectionId) =>
    apiClient.get(`/api/consultant/patient/${connectionId}/profile`),
  
  getPatientVitals: (connectionId, limit = 50) =>
    apiClient.get(`/api/consultant/patient/${connectionId}/vitals`, { params: { limit } }),
  
  terminateConnection: (connectionId) =>
    apiClient.post(`/api/consultant/terminate-connection/${connectionId}`),
};

// ==================== ADMIN ====================
export const adminAPI = {
  getAllUsers: () => apiClient.get('/api/admin/users'),
  
  getUsersByRole: (role) => apiClient.get(`/api/admin/users/by-role/${role}`),
  
  promoteToConsultant: (userId) =>
    apiClient.post(`/api/admin/promote-consultant/${userId}`),
  
  promoteToAdmin: (userId) =>
    apiClient.post(`/api/admin/promote-admin/${userId}`),
  
  demoteToPatient: (userId) =>
    apiClient.post(`/api/admin/demote-patient/${userId}`),
  
  getSystemStats: () => apiClient.get('/api/admin/system-stats'),
};

// ==================== CHAT ====================
export const chatAPI = {
  sendMessage: (connectionId, message) =>
    apiClient.post(`/api/chat/${connectionId}/send`, { message }),
  
  getMessages: (connectionId, limit = 50) =>
    apiClient.get(`/api/chat/${connectionId}/messages`, { params: { limit } }),
};

// ==================== HEALTH ====================
export const healthAPI = {
  check: () => apiClient.get('/health'),
};

export default apiClient;
