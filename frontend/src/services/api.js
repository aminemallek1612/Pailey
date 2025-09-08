import axios from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_BASE_URL || 'http://localhost:8000';

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor for logging
api.interceptors.request.use(
  (config) => {
    console.log(`API Request: ${config.method?.toUpperCase()} ${config.url}`);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// Response interceptor for error handling
api.interceptors.response.use(
  (response) => {
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.data || error.message);
    return Promise.reject(error);
  }
);

export const paymentsAPI = {
  // Create a payment
  createPayment: async (paymentData) => {
    const response = await api.post('/v1/pay', paymentData);
    return response.data;
  },

  // Request a payment
  requestPayment: async (paymentData) => {
    const response = await api.post('/v1/request_payment', paymentData);
    return response.data;
  },

  // Create a payout
  createPayout: async (payoutData) => {
    const response = await api.post('/v1/payout', payoutData);
    return response.data;
  },
};

export const balancesAPI = {
  // Get agent balance
  getBalance: async (agentId, currency = 'usd') => {
    const response = await api.get(`/v1/balance?agent_id=${agentId}&currency=${currency}`);
    return response.data;
  },

  // Get agent transactions
  getTransactions: async (agentId, limit = 50, offset = 0) => {
    const response = await api.get(`/v1/transactions?agent_id=${agentId}&limit=${limit}&offset=${offset}`);
    return response.data;
  },

  // Get all accounts
  getAccounts: async (ownerType = null) => {
    const params = ownerType ? `?owner_type=${ownerType}` : '';
    const response = await api.get(`/v1/accounts${params}`);
    return response.data;
  },

  // Create an account
  createAccount: async (ownerType, ownerId, currency = 'usd') => {
    const response = await api.post('/v1/accounts', null, {
      params: { owner_type: ownerType, owner_id: ownerId, currency }
    });
    return response.data;
  },
};

export const webhooksAPI = {
  // Get webhook events
  getWebhookEvents: async (provider = null, limit = 50) => {
    const params = provider ? `?provider=${provider}&limit=${limit}` : `?limit=${limit}`;
    const response = await api.get(`/v1/webhook/events${params}`);
    return response.data;
  },

  // Run reconciliation
  runReconciliation: async (hoursBack = 24) => {
    const response = await api.get(`/v1/internal/recon?hours_back=${hoursBack}`);
    return response.data;
  },
};

export default api;

