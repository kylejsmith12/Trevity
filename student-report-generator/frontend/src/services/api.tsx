import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:3001/api';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const studentsApi = {
  getAll: async () => {
    const response = await api.get('/students');
    return response.data;
  },
  
  getById: async (studentId: string) => {
    const response = await api.get(`/students/${studentId}`);
    return response.data;
  },
  
  create: async (student: any) => {
    const response = await api.post('/students', student);
    return response.data;
  },
};

export const templatesApi = {
  get: async (studentId: string) => {
    const response = await api.get(`/templates/${studentId}`);
    return response.data;
  },
  
  save: async (studentId: string, template: any) => {
    const response = await api.post(`/templates/${studentId}`, template);
    return response.data;
  },
  
  delete: async (studentId: string) => {
    const response = await api.delete(`/templates/${studentId}`);
    return response.data;
  },
};

export const reportsApi = {
  getAll: async () => {
    const response = await api.get('/reports');
    return response.data;
  },
  
  getByStudent: async (studentId: string) => {
    const response = await api.get(`/reports/student/${studentId}`);
    return response.data;
  },
  
  getById: async (reportId: number) => {
    const response = await api.get(`/reports/${reportId}`);
    return response.data;
  },
  
  generate: async (studentId: string) => {
    const response = await api.post(`/reports/generate/${studentId}`);
    return response.data;
  },
  
  update: async (reportId: number, data: any) => {
    const response = await api.put(`/reports/${reportId}`, data);
    return response.data;
  },
  
  delete: async (reportId: number) => {
    const response = await api.delete(`/reports/${reportId}`);
    return response.data;
  },
};