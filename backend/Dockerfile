FROM python:3.11-slim

WORKDIR /app

# Instalar dependencias del sistema y uv
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*



COPY requirements.txt .
RUN  pip install --no-cache -r requirements.txt

# Copiar aplicación
COPY main.py .
COPY models/ .


# Exponer puerto
EXPOSE 8000

# Comando por defecto (modo API)
ENTRYPOINT ["python", "main.py"]
CMD ["--mode", "api", "--host", "0.0.0.0", "--port", "8000"]