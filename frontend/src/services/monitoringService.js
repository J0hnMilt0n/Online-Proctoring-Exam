import api from "./api";

export const monitoringService = {
  async analyzeFrame(frameData) {
    const response = await api.post("/monitoring/analyze-frame/", frameData);
    return response.data;
  },

  async getWarnings(sessionId) {
    const response = await api.get(`/monitoring/warnings/${sessionId}/`);
    return response.data;
  },

  async getStatistics(sessionId) {
    const response = await api.get(`/monitoring/statistics/${sessionId}/`);
    return response.data.statistics;
  },

  async exportWarningsCSV(sessionId) {
    const response = await api.get(
      `/monitoring/export-warnings/${sessionId}/`,
      {
        responseType: "blob",
      }
    );

    const url = window.URL.createObjectURL(new Blob([response.data]));
    const link = document.createElement("a");
    link.href = url;
    link.setAttribute("download", `warnings_${sessionId}.csv`);
    document.body.appendChild(link);
    link.click();
    link.remove();
  },
};
