FROM python:3.11-alpine



# Evitar archivos .pyc y habilitar logs inmediatos

ENV PYTHONDONTWRITEBYTECODE=1 \

    PYTHONUNBUFFERED=1



WORKDIR /app



# Crear grupo y usuario no-root

RUN addgroup -S appgroup && adduser -S appuser -G appgroup



# Instalar dependencias

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt



# Copiar código y asignar permisos al usuario no-root

COPY app.py .

RUN chown -R appuser:appgroup /app



USER appuser



EXPOSE 5000



# Chequeo de salud interno del contenedor

HEALTHCHECK --interval=30s --timeout=3s --retries=3 \

  CMD wget -qO- http://127.0.0.1:5000/health || exit 1



CMD ["gunicorn", "-b", "0.0.0.0:5000", "--workers", "2", "app:app"]