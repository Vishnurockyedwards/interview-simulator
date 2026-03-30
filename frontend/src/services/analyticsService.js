import api from './api';

const analyticsService = {
  async getDashboard() {
    const response = await api.get('/analytics/dashboard');
    return response.data;
  },

  async getTrends(params = {}) {
    const response = await api.get('/analytics/trends', { params });
    return response.data;
  },

  async getWeakAreas() {
    const response = await api.get('/analytics/weak-areas');
    return response.data;
  },
};

export default analyticsService;
