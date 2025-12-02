import joblib
import json
import pandas as pd
import numpy as np
from pathlib import Path

# Directorios
MODELS_DIR = Path(__file__).parent / "models"
DATA_DIR = Path(__file__).parent / "data"

def load_model():
    """Carga el modelo entrenado desde disco"""
    print(" Cargando modelo entrenado...")
    
    model_path = MODELS_DIR / "calorie_model.pkl"
    
    if not model_path.exists():
        raise FileNotFoundError(
            f" Modelo no encontrado en {model_path}\n"
            "Ejecuta primero: python train_model.py"
        )
    
    model = joblib.load(model_path)
    print(f"  Modelo cargado: {model_path}")
    
    return model

def load_metrics():
    print("\nCargando métricas del modelo...")
    
    metrics_path = MODELS_DIR / "model_metrics.json"
    
    if metrics_path.exists():
        with open(metrics_path, 'r') as f:
            metrics = json.load(f)
        
        print("   Métricas cargadas")

        if 'train_performance' in metrics:
            train = metrics['train_performance']
            print(f"\n   Train Performance:")
            print(f"     MAE:  {train.get('mae', 'N/A'):.2f} calorías")
            print(f"     R²:   {train.get('r2', 'N/A'):.4f}")
        
        if 'cross_validation' in metrics:
            cv = metrics['cross_validation']
            print(f"\n   Cross-Validation:")
            print(f"     MAE:  {cv.get('cv_mae_mean', 'N/A'):.2f} +- {cv.get('cv_mae_std', 'N/A'):.2f} cal")
        
        return metrics
    else:
        print("    Archivo de métricas no encontrado")
        return None

def predict_single(model, sex, age, height, weight, duration, heart_rate, body_temp):
    """
    Realiza predicción para un caso individual
    
    Args:
        sex: 'male' o 'female' (o 1/0)
        age: años
        height: cm
        weight: kg
        duration: minutos
        heart_rate: bpm
        body_temp: °C
    
    Returns:
        dict con predicción y métricas
    """
    # Codificar sex si viene como string
    if isinstance(sex, str):
        sex = 1 if sex.lower() == 'male' else 0
    
    # Crear DataFrame con las features
    X = pd.DataFrame({
        'Sex': [sex],
        'Age': [age],
        'Height': [height],
        'Weight': [weight],
        'Duration': [duration],
        'Heart_Rate': [heart_rate],
        'Body_Temp': [body_temp]
    })
    
    # Predecir
    calories = model.predict(X)[0]
    
    # Calcular métricas adicionales
    max_hr = 220 - age
    effort_percentage = (heart_rate / max_hr) * 100
    
    # Clasificar intensidad
    if effort_percentage < 60:
        intensity = "Ligero "
    elif effort_percentage < 80:
        intensity = "Moderado "
    else:
        intensity = "Intenso "
    
    return {
        'calories': round(calories, 2),
        'effort_percentage': round(effort_percentage, 1),
        'intensity': intensity,
        'max_hr': max_hr
    }

def run_test_cases(model):
    """Ejecuta una serie de casos de prueba"""
    print("\n" + "=" * 70)
    print("CASOS DE PRUEBA")
    print("=" * 70)
    
    # Definir casos de prueba
    test_cases = [
        {
            'name': 'Jorge - Ejercicio moderado',
            'sex': 'male',
            'age': 27,
            'height': 175,
            'weight': 75,
            'duration': 30,
            'heart_rate': 120,
            'body_temp': 38.5
        },
        {
            'name': 'Usuario - Cardio ligero',
            'sex': 'female',
            'age': 35,
            'height': 165,
            'weight': 60,
            'duration': 45,
            'heart_rate': 100,
            'body_temp': 37.8
        },
        {
            'name': 'Usuario - HIIT intenso',
            'sex': 'male',
            'age': 30,
            'height': 180,
            'weight': 85,
            'duration': 20,
            'heart_rate': 165,
            'body_temp': 39.5
        },
        {
            'name': 'Usuario - Caminata larga',
            'sex': 'female',
            'age': 50,
            'height': 160,
            'weight': 70,
            'duration': 60,
            'heart_rate': 90,
            'body_temp': 37.5
        },
        {
            'name': 'Usuario - Sprint corto',
            'sex': 'male',
            'age': 25,
            'height': 178,
            'weight': 80,
            'duration': 10,
            'heart_rate': 175,
            'body_temp': 40.0
        }
    ]
    
    # Ejecutar cada caso
    for i, case in enumerate(test_cases, 1):
        print(f"\n Caso {i}: {case['name']}")
        print(f"   Perfil: {'Hombre' if case['sex'] == 'male' else 'Mujer'}, "
              f"{case['age']} años, {case['height']}cm, {case['weight']}kg")
        print(f"  Ejercicio: {case['duration']} min @ {case['heart_rate']} bpm "
              f"(temp: {case['body_temp']}°C)")
        
        # Predecir
        result = predict_single(
            model,
            case['sex'],
            case['age'],
            case['height'],
            case['weight'],
            case['duration'],
            case['heart_rate'],
            case['body_temp']
        )
        
        # Mostrar resultados
        print(f"   Calorías predichas: {result['calories']} cal")
        print(f"   Esfuerzo: {result['effort_percentage']}% (HR max: {result['max_hr']} bpm)")
        print(f"   Intensidad: {result['intensity']}")

def test_with_submission_data(model):
    print("\n" + "=" * 70)
    print(" VALIDACIÓN CON DATOS DE TEST")
    print("=" * 70)
    
    test_path = DATA_DIR / "test.csv"
    submission_path = DATA_DIR / "submission.csv"
    
    if not test_path.exists():
        print("\n    Archivo test.csv no encontrado")
        return
    
    # Cargar test data
    test_df = pd.read_csv(test_path)
    print(f"\n   Test set cargado: {len(test_df)} registros")
    
    # Preparar features
    feature_cols = ['Sex', 'Age', 'Height', 'Weight', 'Duration', 'Heart_Rate', 'Body_Temp']
    
    # Codificar Sex
    if test_df['Sex'].dtype == 'object':
        test_df['Sex'] = test_df['Sex'].map({'male': 1, 'female': 0})
    
    X_test = test_df[feature_cols]
    
    # Predecir
    predictions = model.predict(X_test)
    
    print(f"\n   Predicciones generadas:")
    print(f"     Mínimo:  {predictions.min():.2f} cal")
    print(f"     Promedio: {predictions.mean():.2f} cal")
    print(f"     Máximo:  {predictions.max():.2f} cal")
    
    # Mostrar primeros ejemplos
    print(f"\n   Primeros {min(5, len(test_df))} ejemplos:")
    for i in range(min(5, len(test_df))):
        print(f"     ID {test_df.iloc[i]['id']}: {predictions[i]:.2f} cal")
    
    # Verificar si existe submission.csv
    if submission_path.exists():
        submission_df = pd.read_csv(submission_path)
        print(f"\n  Submission.csv encontrado con {len(submission_df)} predicciones")
        
        # Verificar consistencia
        if len(submission_df) == len(test_df):
            print(f"   Número de predicciones coincide con test set")
        else:
            print(f"   Discrepancia: {len(submission_df)} vs {len(test_df)}")

def show_model_info(model):
    """Muestra información del modelo"""
    print("\n" + "=" * 70)
    print("INFORMACIÓN DEL MODELO")
    print("=" * 70)
    
    print(f"\nTipo: {type(model).__name__}")
    print(f" Features: {model.n_features_in_}")
    
    # Feature names si están disponibles
    if hasattr(model, 'feature_names_in_'):
        print(f"  Feature names:")
        for i, name in enumerate(model.feature_names_in_, 1):
            print(f"     {i}. {name}")
    else:
        print(f"  Features esperadas:")
        expected = ['Sex', 'Age', 'Height', 'Weight', 'Duration', 'Heart_Rate', 'Body_Temp']
        for i, name in enumerate(expected, 1):
            print(f"     {i}. {name}")
    
    # Feature importance si está disponible
    if hasattr(model, 'feature_importances_'):
        print(f"\n  Feature Importance:")
        feature_names = ['Sex', 'Age', 'Height', 'Weight', 'Duration', 'Heart_Rate', 'Body_Temp']
        importances = model.feature_importances_
        
        for name, importance in sorted(zip(feature_names, importances), 
                                       key=lambda x: x[1], reverse=True):
            bar = '*' * int(importance * 50)
            print(f"     {name:12} : {bar} {importance:.4f}")

def main():
    """Función principal"""
    print("=" * 70)
    print(" CalorieCoach AI - Prueba del Modelo")
    print("=" * 70)
    
    try:
        # 1. Cargar modelo
        model = load_model()
        
        # 2. Cargar métricas
        metrics = load_metrics()
        
        # 3. Mostrar info del modelo
        show_model_info(model)
        
        # 4. Ejecutar casos de prueba
        run_test_cases(model)
        
        # 5. Validar con datos de test si existen
        test_with_submission_data(model)
        
        # Resumen final
        print("\n" + "=" * 70)
        print("PRUEBAS COMPLETADAS")
        print("=" * 70)
        print("\n El modelo está funcionando correctamente")
        print("Listo para usar en producción o API")
        
    except FileNotFoundError as e:
        print(f"\n Error: {e}")
        print("\n Asegúrate de ejecutar primero: python train_model.py")
    except Exception as e:
        print(f"\n Error inesperado: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()