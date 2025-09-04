import apiClient from '../api/client';
import { HealthCheckResponse } from '../types';

export const apiService = {
  // Health check
  healthCheck: async (): Promise<HealthCheckResponse> => {
    const response = await apiClient.get<HealthCheckResponse>('/health/');
    return response.data;
  },
};

export default apiService;