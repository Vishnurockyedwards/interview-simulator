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
    const response = await api.post(`/responses/submit`, {
      question_id: data.questionId,
      answer_text: data.answer,
      is_voice_input: false,
    });
    return response.data;
  },

  async submitVoice(interviewId, data) {
    const formData = new FormData();
    formData.append('audio', data.audio);
    const response = await api.post(
      `/responses/voice?question_id=${data.questionId}`,
      formData,
      { headers: { 'Content-Type': 'multipart/form-data' } }
    );
    return response.data;
  },

  async completeInterview(interviewId) {
    const response = await api.post(`/interviews/${interviewId}/complete`);
    return response.data;
  },
};

export default interviewService;
