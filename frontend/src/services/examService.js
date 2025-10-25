import api from "./api";

export const examService = {
  async getExams() {
    const response = await api.get("/exams/");
    return response.data;
  },

  async getExam(examId) {
    const response = await api.get(`/exams/${examId}/`);
    return response.data;
  },

  async startExam(examId) {
    const response = await api.post(`/exams/${examId}/start/`);
    return response.data;
  },

  async getExamQuestions(examId) {
    const response = await api.get(`/exams/${examId}/questions/`);
    return response.data.questions;
  },

  async submitAnswer(answerData) {
    const response = await api.post("/exams/submit-answer/", answerData);
    return response.data;
  },

  async submitExam(sessionId) {
    const response = await api.post("/exams/submit-exam/", {
      session_id: sessionId,
    });
    return response.data;
  },

  async getMySessions() {
    const response = await api.get("/exams/my-sessions/");
    return response.data.sessions;
  },

  async getSessionDetail(sessionId) {
    const response = await api.get(`/exams/sessions/${sessionId}/`);
    return response.data.session;
  },

  async updateSessionSecurity(sessionId, eventData) {
    const response = await api.post(
      `/exams/sessions/${sessionId}/security/`,
      eventData
    );
    return response.data;
  },
};
