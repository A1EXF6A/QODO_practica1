FROM python:3.12-slim

WORKDIR /app

# Instalar dependencias básicas del sistema
RUN apt-get update && apt-get install -y \
    git \
    curl \
    nano \
    && rm -rf /var/lib/apt/lists/*

# Configurar PYTHONPATH para que pytest y python encuentren los módulos
ENV PYTHONPATH=/app

# Copiar el archivo de requisitos e instalarlos
COPY requirements.txt .
RUN pip install --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

# Instalar Qodo Cover (Cover Agent) directamente desde el repositorio de GitHub
RUN pip install --no-cache-dir git+https://github.com/qodo-ai/qodo-cover.git

# Copiar el resto del código fuente del proyecto
COPY . .

# Por defecto, iniciamos en bash para permitir interactividad en el contenedor
CMD ["bash"]
