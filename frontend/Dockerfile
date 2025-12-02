FROM node:20-alpine

WORKDIR /app

# Copiar package files
COPY package*.json ./

# Instalar dependencias
RUN npm install

# Copiar codigo del frontend
COPY . .

# Exponer puerto
EXPOSE 5173

# Comando para ejecutar en modo dev
CMD ["npm", "run", "dev", "--", "--host", "0.0.0.0"]