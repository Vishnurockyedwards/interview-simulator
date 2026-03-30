import api from './api';

const interviewService = {
  async createInterview(data) {
    const response = await api.post('/interviews', data);
    return response.data;
  },

  async getInterviews(params = {}) {
    const response = await api.get('/interviews', { params });
    return response.data;
  },

  async getInterview(id) {
    const response = await api.get(`/interviews/${id}`);
    return response.data;
  },

  async submitAnswer(interviewId, data) {
    const response = await api.post(`/interviews/${interviewId}/answer`, data);
    return response.data;
  },

  async submitVoice(interviewId, data) {
    const response = await api.post(`/interviews/${interviewId}/voice`, data);
    return response.data;
  },

  async completeInterview(interviewId) {
    const response = await api.post(`/interviews/${interviewId}/complete`);
    return response.data;
  },
};

export default interviewService;
