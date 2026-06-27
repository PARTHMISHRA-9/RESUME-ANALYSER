import apiClient from '../api/apiClient';

const resumeService = {
  uploadResume: async (formData, onUploadProgress) => {
    const response = await apiClient.post('/resume/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
      onUploadProgress,
    });
    return response.data;
  },

  getResumes: async (page = 1, limit = 10) => {
    const response = await apiClient.get('/resume/history', { params: { page, limit } });
    return response.data;
  },

  getResume: async (id) => {
    const response = await apiClient.get(`/resume/${id}`);
    return response.data;
  },

  deleteResume: async (id) => {
    const response = await apiClient.delete(`/resume/${id}`);
    return response.data;
  },

  downloadResume: async (id) => {
    const response = await apiClient.get(`/resume/${id}/download`, {
      responseType: 'blob',
    });
    return response.data;
  },

  analyzeResume: async (id, jobDescription = '') => {
    const response = await apiClient.post(`/resume/${id}/analyze`, { jobDescription });
    return response.data;
  },
};

export default resumeService;
