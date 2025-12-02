# CalorieCoach AI

Sistema Inteligente de Predicción y Planificación de Gasto Calórico usando Machine Learning.

## Demo

![CalorieCoach AI Demo](demo.gif)

## Características

### 1. Predicción Directa
Predice las calorías que quemarás dado un perfil de usuario y parámetros de ejercicio:
- Input: Duración, Frecuencia Cardíaca, Temperatura Corporal
- Output: Calorías quemadas, porcentaje de esfuerzo, zona de frecuencia cardíaca, intensidad del ejercicio

### 2. Predicción Inversa
Calcula cuánto tiempo debes ejercitarte para alcanzar una meta calórica específica:
- Input: Meta de calorías (ej: 500 cal)
- Output: 3 opciones de ejercicio 
- Cada opción incluye: duración necesaria, frecuencia cardíaca objetivo, nivel de esfuerzo
- Usa `scipy.optimize` con búsqueda exhaustiva

### 3. Comparador de Escenarios
Compara múltiples escenarios de ejercicio lado a lado:
- Input: Lista de escenarios (nombre, duración, frecuencia cardíaca)
- Output: Tabla comparativa con predicciones
- Identifica: el más eficiente, el que quema más calorías, el más cómodo

## Modelo de Machine Learning

El modelo fue entrenado usando un **enfoque híbrido (Voting Regressor)** para optimizar tanto la precisión como la capacidad de extrapolación:

### Solución Implementada


1. **Ridge Regression (Modelo Lineal)**: Excelente para entender la tendencia general y extrapolar.

2. **XGBoost**: Se encarga de capturar las sutilezas no lineales.

### Características del Modelo
- **Features**: Género, Edad, Altura, Peso, Duración, Frecuencia Cardíaca, Temperatura Corporal
- **Target**: Calorías quemadas
- **Algoritmo de optimización**: `scipy.optimize` 

## Stack Tecnológico

### Backend
- **FastAPI** - Framework web moderno y rápido
- **XGBoost** - Modelo de Machine Learning
- **Ridge Regression** - Modelo lineal para extrapolación
- **Scipy** - Optimización numérica
- **Pydantic** - Validación de datos
- **Uvicorn** - Servidor ASGI

### Frontend
- **Vue 3** - Framework JavaScript progresivo
- **TypeScript** - Tipado estático
- **Tailwind CSS** - Framework de estilos
- **Vite** - Build tool

## Desarrollo

### Requisitos Previos
- Python 3.11+
- Node.js 20+
- uv (gestor de paquetes Python)

### Backend

```bash
# Navegar al directorio del backend
cd backend

# Instalar uv (si no lo tienes)
pip install uv

# Sincronizar dependencias
uv sync

# Activar entorno virtual
source .venv/bin/activate  # Linux/Mac
# o
.venv\Scripts\activate  # Windows

# Entrenar el modelo (requerido antes de ejecutar)
python train_model.py

uv run main.py
```


### Frontend

```bash
# Navegar al directorio del frontend
cd frontend

# Instalar dependencias
npm install

# Ejecutar servidor de desarrollo
npm run dev
```

El frontend estará disponible en: http://localhost:5173

## Docker

### Construcción y Ejecución

```bash
# Construir y levantar todos los servicios
docker-compose up --build

# O en segundo plano
docker-compose up -d --build

# Detener servicios
docker-compose down
```

### Acceso a los Servicios

Una vez que los contenedores estén corriendo:

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000


## Estructura del Proyecto

```
caloriecoach-ai/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   └── main.py          # API FastAPI
│   ├── models/
│   │   ├── calorie_model.pkl
│   │   └── model_metrics.json
│   ├── data/
│   │   ├── train.csv
│   │   └── test.csv
│   ├── train_model.py       # Script de entrenamiento
│   ├── test_model.py        # Script de pruebas
│   └── pyproject.toml
├── frontend/
│   ├── src/
│   │   ├── CalorieCoach.vue # Componente principal
│   │   ├── api.ts           # Cliente API
│   │   └── types.ts         # Tipos TypeScript
│   └── package.json
├── Dockerfile.backend
├── Dockerfile.frontend
├── docker-compose.yml
└── README.md
```

## API Endpoints

### `POST /api/v1/predict`
Predicción directa de calorías quemadas.

### `POST /api/v1/inverse`
Predicción inversa - encuentra duración para alcanzar meta calórica.

### `POST /api/v1/compare`
Compara múltiples escenarios de ejercicio.

### `GET /api/v1/health`
Health check del servicio.

## Uso del Sistema

1. **Ingresa tu perfil**: Edad, género, altura, peso
2. **Elige una funcionalidad**:
   - Predicción directa: Calcula calorías para un ejercicio específico
   - Predicción inversa: Planifica ejercicio para alcanzar una meta
   - Comparar: Evalúa diferentes opciones de ejercicio
3. **Obtén resultados**: El sistema te muestra predicciones personalizadas


## Licencia

MIT License - Proyecto académico para demostración educativa.