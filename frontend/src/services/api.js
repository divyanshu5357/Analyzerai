import axios from 'axios';

let apiBaseUrl = import.meta.env.VITE_API_URL;

const isLocalAddress = (url) => {
  return url && (url.includes('localhost') || url.includes('127.0.0.1'));
};

const isRemoteClient = typeof window !== 'undefined' && 
                       window.location.hostname !== 'localhost' && 
                       window.location.hostname !== '127.0.0.1';

if (!apiBaseUrl || (isRemoteClient && isLocalAddress(apiBaseUrl))) {
  if (isRemoteClient) {
    apiBaseUrl = 'https://collegeanalyzer.onrender.com';
  } else {
    apiBaseUrl = 'http://127.0.0.1:8000';
  }
}

if (apiBaseUrl.endsWith('/')) {
  apiBaseUrl = apiBaseUrl.slice(0, -1);
}
if (!apiBaseUrl.endsWith('/api')) {
  apiBaseUrl = `${apiBaseUrl}/api`;
}

const API_BASE = apiBaseUrl;

export const uploadDataset = async (file) => {
  const formData = new FormData();
  formData.append('file', file);
  const response = await axios.post(`${API_BASE}/upload`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  });
  return response.data;
};

export const getProfile = async (datasetId) => {
  const response = await axios.get(`${API_BASE}/dataset/${datasetId}/profile`);
  return response.data;
};

export const getQuality = async (datasetId) => {
  const response = await axios.get(`${API_BASE}/dataset/${datasetId}/quality`);
  return response.data;
};

export const getDataTable = async (datasetId, page = 1, pageSize = 50, search = '', filterCol = '', filterVal = '') => {
  const response = await axios.get(`${API_BASE}/dataset/${datasetId}/data`, {
    params: { page, page_size: pageSize, search, filter_col: filterCol, filter_val: filterVal }
  });
  return response.data;
};

export const getAnalytics = async (datasetId) => {
  const response = await axios.get(`${API_BASE}/dataset/${datasetId}/analytics`);
  return response.data;
};

export const getDimensionData = async (datasetId, dimension, limit = 20) => {
  const response = await axios.get(`${API_BASE}/dataset/${datasetId}/dimension/${dimension}`, {
    params: { limit }
  });
  return response.data;
};

export const getComparisonsList = async (datasetId) => {
  const response = await axios.get(`${API_BASE}/dataset/${datasetId}/comparisons`);
  return response.data;
};

export const runComparison = async (datasetId, dimension) => {
  const response = await axios.get(`${API_BASE}/dataset/${datasetId}/comparison/${dimension}`);
  return response.data;
};

export const getMLResults = async (datasetId) => {
  const response = await axios.get(`${API_BASE}/dataset/${datasetId}/ml`);
  return response.data;
};

export const queryAIAssistant = async (datasetId, query, activeContext = {}) => {
  const response = await axios.post(`${API_BASE}/dataset/${datasetId}/assistant`, {
    query,
    active_context: activeContext
  });
  return response.data;
};
