// types.ts - Tipos para la API de CalorieCoach

export interface UserProfile {
  age: number;
  gender: 'male' | 'female';
  height: number;
  weight: number;
}

export interface ExerciseParams {
  duration: number;
  heart_rate: number;
  body_temp?: number;
}

export interface PredictRequest {
  user_profile: UserProfile;
  exercise_params: ExerciseParams;
}

export interface PredictResponse {
  success: boolean;
  data: {
    calories_burned: number;
    effort_percentage: number;
    intensity_level: string;
    heart_rate_zone: string;
    estimated_body_temp: number;
    max_heart_rate: number;
  };
}

export interface InverseRequest {
  user_profile: UserProfile;
  target_calories: number;
}

export interface InverseOption {
  id: string;
  intensity: 'light' | 'moderate' | 'high';
  duration_minutes: number;
  heart_rate_avg: number;
  body_temp: number;
  effort_percentage: number;
  calories_predicted: number;
  is_recommended: boolean;
}

export interface InverseResponse {
  success: boolean;
  data: {
    target_calories: number;
    options: InverseOption[];
    recommendation: string;
  };
}

export interface Scenario {
  id: string;
  name: string;
  duration: number;
  heart_rate: number;
}

export interface CompareRequest {
  user_profile: UserProfile;
  scenarios: Scenario[];
}

export interface ScenarioPrediction {
  scenario_id: string;
  scenario_name: string;
  calories_burned: number;
  efficiency: number;
  effort_percentage: number;
  intensity_level: string;
  body_temp: number;
}

export interface CompareResponse {
  success: boolean;
  data: {
    total_scenarios: number;
    predictions: ScenarioPrediction[];
    comparison: {
      most_efficient: string;
      most_calories: string;
      most_comfortable: string;
    };
  };
}