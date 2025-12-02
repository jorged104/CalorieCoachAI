"""
Script de entrenamiento del modelo CalorieCoach AI (MEJORADO)
Usa un VotingRegressor (XGBoost + Ridge) para mejor generalización y extrapolación.

Autor: Jorge - CHN / Universidad Galileo
Dataset: train.csv, test.csv
"""
import pandas as pd
import numpy as np
from pathlib import Path
import joblib
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import cross_val_score
from sklearn.linear_model import Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.ensemble import VotingRegressor
import xgboost as xgb
import json

# Directorios
DATA_DIR = Path(__file__).parent / "data"
MODELS_DIR = Path(__file__).parent / "models"
MODELS_DIR.mkdir(exist_ok=True)

def load_data():
    """Carga los datasets train y test"""
    print("Cargando datasets...")
    
    train_path = DATA_DIR / "train.csv"
    test_path = DATA_DIR / "test.csv"
    
    if not train_path.exists():
        raise FileNotFoundError(f"Archivo train.csv no encontrado en {DATA_DIR}")
    if not test_path.exists():
        raise FileNotFoundError(f"Archivo test.csv no encontrado en {DATA_DIR}")
    
    train_df = pd.read_csv(train_path)
    test_df = pd.read_csv(test_path)
    
    print(f"  Train: {len(train_df)} registros")
    print(f"  Test:  {len(test_df)} registros")
    
    return train_df, test_df

def prepare_features(train_df, test_df):
    
    # Mapeo de sexo (male=1, female=0)
    train_df['Sex'] = train_df['Sex'].map({'male': 1, 'female': 0})
    test_df['Sex'] = test_df['Sex'].map({'male': 1, 'female': 0})
    
    # Features para el modelo
    feature_cols = ['Sex', 'Age', 'Height', 'Weight', 'Duration', 'Heart_Rate', 'Body_Temp']
    
    X_train = train_df[feature_cols]
    y_train = train_df['Calories']
    X_test = test_df[feature_cols]
    
    # Verificación de nulos
    if X_train.isnull().sum().sum() > 0:
        print(f"   Advertencia: Valores nulos en train imputados con media.")
        X_train = X_train.fillna(X_train.mean())
        
    if X_test.isnull().sum().sum() > 0:
        X_test = X_test.fillna(X_test.mean())
    
    return X_train, y_train, X_test, test_df['id']

def train_hybrid_model(X_train, y_train):
    """
    Entrena un modelo híbrido:
    1. Ridge (Lineal): Para capturar la tendencia global y extrapolar fuera de rango.
    2. XGBoost: Para capturar las no-linealidades complejas.
    """
    
    print(" Configurando modelo híbrido (XGBoost + Ridge)...")

    # 1. Pipeline Lineal (Requiere escalado)
    ridge_pipe = Pipeline([
        ('scaler', StandardScaler()),
        ('ridge', Ridge(alpha=1.0))
    ])

    # 2. Modelo XGBoost (Optimizado para no sobreajustar)
    xgb_model = xgb.XGBRegressor(
        objective='reg:squarederror',
        learning_rate=0.05,
        max_depth=6,             # Reducido de 7 a 6 para evitar overfitting
        min_child_weight=4,      # Aumentado para generalizar mejor
        subsample=0.8,
        colsample_bytree=0.8,
        n_estimators=300,
        random_state=42,
        n_jobs=-1,
        eval_metric='mae'
    )

    # 3. Voting Regressor
    # Combinamos ambos modelos. Weights controla cuánto confiamos en cada uno.
    # .4 para lineal y .6 para XGB suele dar buen equilibrio entre rango y precisión.
    voting_model = VotingRegressor(
        estimators=[
            ('linear', ridge_pipe), 
            ('xgb', xgb_model)
        ],
        weights=[0.4, 0.6] 
    )
    
    print("   Entrenando VotingRegressor...")
    voting_model.fit(X_train, y_train)
    
    print("  Modelo híbrido entrenado exitosamente")
    
    return voting_model

def evaluate_with_cv(model, X_train, y_train):
    """Evalúa modelo con cross-validation"""
    
    cv_mae_scores = -cross_val_score(
        model, X_train, y_train, 
        cv=5, 
        scoring='neg_mean_absolute_error',
        n_jobs=-1
    )
    
    cv_r2_scores = cross_val_score(
        model, X_train, y_train,
        cv=5,
        scoring='r2',
        n_jobs=-1
    )
    
    print(f"  CV MAE:  {cv_mae_scores.mean():.2f} ± {cv_mae_scores.std():.2f} calorías")
    print(f"  CV R²:   {cv_r2_scores.mean():.4f} ± {cv_r2_scores.std():.4f}")
    
    return {
        'cv_mae_mean': float(cv_mae_scores.mean()),
        'cv_mae_std': float(cv_mae_scores.std()),
        'cv_r2_mean': float(cv_r2_scores.mean()),
        'cv_r2_std': float(cv_r2_scores.std())
    }

def evaluate_train_performance(model, X_train, y_train):
    
    y_pred = model.predict(X_train)
    
    mae = mean_absolute_error(y_train, y_pred)
    rmse = np.sqrt(mean_squared_error(y_train, y_pred))
    r2 = r2_score(y_train, y_pred)
    
    print(f"  MAE Train:  {mae:.2f} calorías")
    print(f"  RMSE Train: {rmse:.2f} calorías")
    print(f"  R² Train:   {r2:.4f}")
    
    # Nota: VotingRegressor no tiene feature_importances_ directo fácilmente accesible
    # para imprimir sin acceder a los estimadores internos, así que lo omitimos en el print simple.
    
    return {
        'mae': float(mae),
        'rmse': float(rmse),
        'r2': float(r2)
    }

def generate_predictions(model, X_test, test_ids):
    print("\n Generando predicciones para test set...")
    
    predictions = model.predict(X_test)
    
    submission_df = pd.DataFrame({
        'id': test_ids,
        'Calories': predictions
    })
    
    submission_path = DATA_DIR / "submission.csv"
    submission_df.to_csv(submission_path, index=False)
    
    print(f"   Predicciones guardadas en: {submission_path}")
    print(f"   Rango: {predictions.min():.1f} - {predictions.max():.1f} cal")
    
    return submission_path

def save_model_and_metrics(model, train_metrics, cv_metrics):
    """Guarda el modelo y sus métricas"""
    
    model_path = MODELS_DIR / "calorie_model.pkl"
    joblib.dump(model, model_path)
    print(f"  Modelo guardado: {model_path}")
    
    all_metrics = {
        'train_performance': train_metrics,
        'cross_validation': cv_metrics,
        'model_info': {
            'model_type': 'VotingRegressor (Ridge + XGBoost)',
            'features': ['Sex', 'Age', 'Height', 'Weight', 'Duration', 'Heart_Rate', 'Body_Temp']
        }
    }

    metrics_path = MODELS_DIR / "model_metrics.json"
    with open(metrics_path, 'w') as f:
        json.dump(all_metrics, f, indent=2)
    print(f"   Métricas guardadas: {metrics_path}")
    
    return model_path

def main():
    """Función principal de entrenamiento"""
    print("=" * 70)
    print("CalorieCoach AI - Entrenamiento Híbrido (Robustness)")
    print("=" * 70)
    
    # 1. Cargar datos
    train_df, test_df = load_data()
    
    # 2. Preparar features
    X_train, y_train, X_test, test_ids = prepare_features(train_df, test_df)
    
    # 3. Entrenar modelo híbrido
    model = train_hybrid_model(X_train, y_train)
    
    # 4. Evaluar
    cv_metrics = evaluate_with_cv(model, X_train, y_train)
    train_metrics = evaluate_train_performance(model, X_train, y_train)
    
    # 5. Generar predicciones
    submission_path = generate_predictions(model, X_test, test_ids)
    
    # 6. Guardar
    model_path = save_model_and_metrics(model, train_metrics, cv_metrics)
    
    print("\n" + "=" * 70)
    print(" ENTRENAMIENTO COMPLETADO!")
    print("=" * 70)

if __name__ == "__main__":
    main()