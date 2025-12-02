// api.ts - Cliente API para CalorieCoach

import type {
  PredictRequest,
  PredictResponse,
  InverseRequest,
  InverseResponse,
  CompareRequest,
  CompareResponse
} from './types';

const API_BASE_URL = 'http://localhost:8000';

class CalorieCoachAPI {
  private baseURL: string;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
  }

  async predict(request: PredictRequest): Promise<PredictResponse> {
    const response = await fetch(`${this.baseURL}/api/v1/predict`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`Error: ${response.statusText}`);
    }

    return response.json();
  }

  async inverse(request: InverseRequest): Promise<InverseResponse> {
    const response = await fetch(`${this.baseURL}/api/v1/inverse`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`Error: ${response.statusText}`);
    }

    return response.json();
  }

  async compare(request: CompareRequest): Promise<CompareResponse> {
    const response = await fetch(`${this.baseURL}/api/v1/compare`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      throw new Error(`Error: ${response.statusText}`);
    }

    return response.json();
  }

  async health(): Promise<any> {
    const response = await fetch(`${this.baseURL}/api/v1/health`);
    
    if (!response.ok) {
      throw new Error(`Error: ${response.statusText}`);
    }

    return response.json();
  }
}

export const api = new CalorieCoachAPI();