import api from "./api";

export const authService = {
  async register(userData) {
    const response = await api.post("/auth/register/", userData);
    return response.data;
  },

  async login(credentials) {
    const response = await api.post("/auth/login/", credentials);
    if (response.data.tokens) {
      localStorage.setItem("access_token", response.data.tokens.access);
      localStorage.setItem("refresh_token", response.data.tokens.refresh);
      localStorage.setItem("user", JSON.stringify(response.data.user));
    }
    return response.data;
  },

  async logout() {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
    localStorage.removeItem("user");
  },

  async getProfile() {
    const response = await api.get("/auth/profile/");
    return response.data.user;
  },

  async verifyID(formData) {
    const response = await api.post("/auth/verify-id/", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data;
  },

  async verifyFace(formData) {
    const response = await api.post("/auth/verify-face/", formData, {
      headers: {
        "Content-Type": "multipart/form-data",
      },
    });
    return response.data;
  },

  async getVerificationHistory() {
    const response = await api.get("/auth/verification-history/");
    return response.data.attempts;
  },

  getCurrentUser() {
    const userStr = localStorage.getItem("user");
    return userStr ? JSON.parse(userStr) : null;
  },

  isAuthenticated() {
    return !!localStorage.getItem("access_token");
  },
};
