from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator
from typing import List, Literal, Optional
import joblib
import numpy as np
from pathlib import Path
from scipy.optimize import minimize
import uvicorn

# ============================================================================
# CONFIGURACIÓN
# ============================================================================

app = FastAPI(
    title="CalorieCoach AI API",
    description="Sistema inteligente de predicción y planificación de gasto calórico",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS para desarrollo
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: especificar dominios permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Cargar modelo al inicio
MODELS_DIR = Path(__file__).parent / "models"
MODEL_PATH = MODELS_DIR / "calorie_model.pkl"

model = None

@app.on_event("startup")
async def load_model():
    """Carga el modelo al iniciar la aplicación"""
    global model
    if MODEL_PATH.exists():
        model = joblib.load(MODEL_PATH)
        print(f"Modelo cargado: {MODEL_PATH}")
    else:
        print(f" Modelo no encontrado en {MODEL_PATH}")
        print("   Ejecuta: python train_model.py")


# ============================================================================
# MODELOS PYDANTIC (SCHEMAS)
# ============================================================================

class UserProfile(BaseModel):
    """Perfil biométrico del usuario"""
    age: int = Field(..., ge=18, le=100, description="Edad en años")
    gender: Literal["male", "female"] = Field(..., description="Género")
    height: float = Field(..., ge=120, le=250, description="Altura en cm")
    weight: float = Field(..., ge=30, le=200, description="Peso en kg")
    
    class Config:
        json_schema_extra = {
            "example": {
                "age": 27,
                "gender": "male",
                "height": 175,
                "weight": 75
            }
        }


class ExerciseParams(BaseModel):
    """Parámetros del ejercicio"""
    duration: float = Field(..., ge=1, le=300, description="Duración en minutos")
    heart_rate: float = Field(..., ge=60, le=220, description="Frecuencia cardíaca en bpm")
    body_temp: Optional[float] = Field(None, ge=35, le=42, description="Temperatura corporal en °C (opcional)")
    
    class Config:
        json_schema_extra = {
            "example": {
                "duration": 30,
                "heart_rate": 120,
                "body_temp": 38.5
            }
        }


class PredictRequest(BaseModel):
    user_profile: UserProfile
    exercise_params: ExerciseParams
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_profile": {
                    "age": 27,
                    "gender": "male",
                    "height": 175,
                    "weight": 75
                },
                "exercise_params": {
                    "duration": 30,
                    "heart_rate": 120,
                    "body_temp": 38.5
                }
            }
        }


class PredictResponse(BaseModel):
    success: bool
    data: dict
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "calories_burned": 285.4,
                    "effort_percentage": 62.2,
                    "intensity_level": "moderate",
                    "heart_rate_zone": "aerobic",
                    "estimated_body_temp": 38.5,
                    "max_heart_rate": 193
                }
            }
        }


class InverseRequest(BaseModel):
    user_profile: UserProfile
    target_calories: float = Field(..., ge=50, le=2000, description="Meta de calorías a quemar")
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_profile": {
                    "age": 27,
                    "gender": "male",
                    "height": 175,
                    "weight": 75
                },
                "target_calories": 500
            }
        }


class InverseOption(BaseModel):
    id: str
    intensity: Literal["light", "moderate", "high"]
    duration_minutes: float
    heart_rate_avg: int
    body_temp: float
    effort_percentage: int
    calories_predicted: float
    is_recommended: bool = False


class InverseResponse(BaseModel):
    success: bool
    data: dict
    
    class Config:
        json_schema_extra = {
            "example": {
                "success": True,
                "data": {
                    "target_calories": 500,
                    "options": [
                        {
                            "id": "option_light",
                            "intensity": "light",
                            "duration_minutes": 60.0,
                            "heart_rate_avg": 95,
                            "body_temp": 37.8,
                            "effort_percentage": 49,
                            "calories_predicted": 500.0,
                            "is_recommended": False
                        },
                        {
                            "id": "option_moderate",
                            "intensity": "moderate",
                            "duration_minutes": 42.0,
                            "heart_rate_avg": 120,
                            "body_temp": 38.5,
                            "effort_percentage": 62,
                            "calories_predicted": 500.0,
                            "is_recommended": True
                        },
                        {
                            "id": "option_high",
                            "intensity": "high",
                            "duration_minutes": 28.0,
                            "heart_rate_avg": 145,
                            "body_temp": 39.2,
                            "effort_percentage": 75,
                            "calories_predicted": 500.0,
                            "is_recommended": False
                        }
                    ],
                    "recommendation": "Opción moderada recomendada para tu perfil"
                }
            }
        }


class Scenario(BaseModel):
    id: str
    name: str
    duration: float = Field(..., ge=1, le=300)
    heart_rate: float = Field(..., ge=60, le=220)


class CompareRequest(BaseModel):
    user_profile: UserProfile
    scenarios: List[Scenario] = Field(..., min_length=2, max_length=5)
    
    class Config:
        json_schema_extra = {
            "example": {
                "user_profile": {
                    "age": 27,
                    "gender": "male",
                    "height": 175,
                    "weight": 75
                },
                "scenarios": [
                    {
                        "id": "scenario_1",
                        "name": "Cardio Ligero",
                        "duration": 30,
                        "heart_rate": 105
                    },
                    {
                        "id": "scenario_2",
                        "name": "HIIT Session",
                        "duration": 20,
                        "heart_rate": 155
                    }
                ]
            }
        }


class CompareResponse(BaseModel):
    success: bool
    data: dict


def estimate_body_temp(heart_rate: float) -> float:
    return 37.0 + (heart_rate - 70) * 0.025


def calculate_max_heart_rate(age: int) -> int:
    return 220 - age


def calculate_effort_percentage(heart_rate: float, age: int) -> float:
    max_hr = calculate_max_heart_rate(age)
    return round((heart_rate / max_hr) * 100, 1)


def classify_intensity(effort_percentage: float) -> str:
    if effort_percentage < 60:
        return "light"
    elif effort_percentage < 80:
        return "moderate"
    else:
        return "high"


def get_heart_rate_zone(effort_percentage: float) -> str:
    if effort_percentage < 60:
        return "warm_up"
    elif effort_percentage < 70:
        return "fat_burn"
    elif effort_percentage < 80:
        return "aerobic"
    elif effort_percentage < 90:
        return "anaerobic"
    else:
        return "maximum"


def encode_gender(gender: str) -> int:
    return 1 if gender.lower() == "male" else 0


def predict_calories(
    model,
    age: int,
    gender: str,
    height: float,
    weight: float,
    duration: float,
    heart_rate: float,
    body_temp: Optional[float] = None
) -> float:
    """
    
    Args:
        model: Modelo XGBoost cargado
        age, gender, height, weight, duration, heart_rate, body_temp: Features
    
    Returns:
        Calorías predichas
    """
    if body_temp is None:
        body_temp = estimate_body_temp(heart_rate)
    
    gender_encoded = encode_gender(gender)
    
    print(f'genero : {gender_encoded} , Edad: {age} , Altura: {height} , Peso: {weight} , Duracion: {duration} , heart_rate: {heart_rate} , body_temp: {body_temp}')

    X = np.array([[
        gender_encoded,
        age,
        height,
        weight,
        duration,
        heart_rate,
        body_temp
    ]])
    
    calories = model.predict(X)[0]
    return float(calories)


def find_duration_for_target(
    model,
    user_profile: UserProfile,
    target_calories: float,
    target_heart_rate: int
) -> float:
    """
    Encuentra la duración necesaria para alcanzar calorías objetivo
    usando optimización numérica (scipy)
    
    Args:
        model: Modelo entrenado
        user_profile: Perfil del usuario
        target_calories: Calorías objetivo
        target_heart_rate: HR objetivo fijo
    
    Returns:
        Duración en minutos necesaria
    """
    
    def objective(duration):
        pred_calories = predict_calories(
            model,
            user_profile.age,
            user_profile.gender,
            user_profile.height,
            user_profile.weight,
            duration[0],
            target_heart_rate,
            estimate_body_temp(target_heart_rate)
        )
        return (pred_calories - target_calories) ** 2
    
    result = minimize(
        objective,
        x0=[30],  
        bounds=[(5, 180)], 
        method='L-BFGS-B'
    )
    
    return float(result.x[0])


@app.get("/api/v1/health")
async def health_check():
    """
    Health check del servicio
    
    Returns:
        Estado del servicio y modelo
    """
    model_loaded = model is not None
    
    return {
        "status": "healthy" if model_loaded else "degraded",
        "version": "1.0.0",
        "model": {
            "loaded": model_loaded,
            "type": "XGBoost Regressor" if model_loaded else None,
            "features": 7 if model_loaded else None
        }
    }


@app.post("/api/v1/predict", response_model=PredictResponse)
async def predict(request: PredictRequest):
    """
    Predicción directa de calorías quemadas
    
    Args:
        request: Datos del usuario y parámetros de ejercicio
    
    Returns:
        Predicción de calorías y métricas adicionales
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Modelo no disponible")
    
    try:
        profile = request.user_profile
        exercise = request.exercise_params
        
        calories = predict_calories(
            model,
            profile.age,
            profile.gender,
            profile.height,
            profile.weight,
            exercise.duration,
            exercise.heart_rate,
            exercise.body_temp
        )
        
        effort = calculate_effort_percentage(exercise.heart_rate, profile.age)
        intensity = classify_intensity(effort)
        hr_zone = get_heart_rate_zone(effort)
        max_hr = calculate_max_heart_rate(profile.age)
        body_temp = exercise.body_temp or estimate_body_temp(exercise.heart_rate)
        
        return {
            "success": True,
            "data": {
                "calories_burned": round(calories, 2),
                "effort_percentage": effort,
                "intensity_level": intensity,
                "heart_rate_zone": hr_zone,
                "estimated_body_temp": round(body_temp, 1),
                "max_heart_rate": max_hr
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en predicción: {str(e)}")


@app.post("/api/v1/inverse", response_model=InverseResponse)
async def inverse_predict(request: InverseRequest):
    """
    Predicción inversa: calcula duración e intensidad necesarias
    para alcanzar una meta calórica (FEATURE ESTRELLA)
    
    Args:
        request: Perfil del usuario y meta calórica
    
    Returns:
        3 opciones (ligero/moderado/intenso) para alcanzar la meta
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Modelo no disponible")
    
    try:
        profile = request.user_profile
        target = request.target_calories
        
        max_hr = calculate_max_heart_rate(profile.age)
        
        heart_rates = {
            "light": int(max_hr * 0.55),      
            "moderate": int(max_hr * 0.70),   
            "high": int(max_hr * 0.85)        
        }
        
        options = []
        
        for intensity, hr in heart_rates.items():
            duration = find_duration_for_target(model, profile, target, hr)
            
    
            calories_pred = predict_calories(
                model,
                profile.age,
                profile.gender,
                profile.height,
                profile.weight,
                duration,
                hr
            )
            
            effort = calculate_effort_percentage(hr, profile.age)
            body_temp = estimate_body_temp(hr)
            
            option = {
                "id": f"option_{intensity}",
                "intensity": intensity,
                "duration_minutes": round(duration, 1),
                "heart_rate_avg": hr,
                "body_temp": round(body_temp, 1),
                "effort_percentage": int(effort),
                "calories_predicted": round(calories_pred, 1),
                "is_recommended": intensity == "moderate"  # Moderado es recomendado
            }
            
            options.append(option)
        
        intensity_order = {"light": 1, "moderate": 2, "high": 3}
        options.sort(key=lambda x: intensity_order[x["intensity"]])
        
        return {
            "success": True,
            "data": {
                "target_calories": target,
                "options": options,
                "recommendation": "Opción moderada recomendada para tu perfil"
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en predicción inversa: {str(e)}")


@app.post("/api/v1/compare", response_model=CompareResponse)
async def compare_scenarios(request: CompareRequest):
    """
    Compara múltiples escenarios de ejercicio
    
    Args:
        request: Perfil del usuario y lista de escenarios a comparar
    
    Returns:
        Predicciones y métricas comparativas para cada escenario
    """
    if model is None:
        raise HTTPException(status_code=503, detail="Modelo no disponible")
    
    try:
        profile = request.user_profile
        scenarios = request.scenarios
        
        predictions = []
        
        for scenario in scenarios:
            calories = predict_calories(
                model,
                profile.age,
                profile.gender,
                profile.height,
                profile.weight,
                scenario.duration,
                scenario.heart_rate
            )
            
            effort = calculate_effort_percentage(scenario.heart_rate, profile.age)
            intensity = classify_intensity(effort)
            efficiency = calories / scenario.duration  # cal/min
            body_temp = estimate_body_temp(scenario.heart_rate)
            
            prediction = {
                "scenario_id": scenario.id,
                "scenario_name": scenario.name,
                "calories_burned": round(calories, 2),
                "efficiency": round(efficiency, 2),
                "effort_percentage": effort,
                "intensity_level": intensity,
                "body_temp": round(body_temp, 1)
            }
            
            predictions.append(prediction)

        most_efficient = max(predictions, key=lambda x: x["efficiency"])
        most_calories = max(predictions, key=lambda x: x["calories_burned"])
        most_comfortable = min(predictions, key=lambda x: x["effort_percentage"])
        
        return {
            "success": True,
            "data": {
                "total_scenarios": len(predictions),
                "predictions": predictions,
                "comparison": {
                    "most_efficient": most_efficient["scenario_id"],
                    "most_calories": most_calories["scenario_id"],
                    "most_comfortable": most_comfortable["scenario_id"]
                }
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en comparación: {str(e)}")

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )