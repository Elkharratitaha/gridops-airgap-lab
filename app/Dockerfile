# --- STAGE 1 : Builder (on installe les dépendances) ---
FROM python:3.12-slim AS builder

WORKDIR /build
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# --- STAGE 2 : Runtime (image finale légère et durcie) ---
FROM python:3.12-slim

# Création d'un utilisateur non-root (Hardening)
RUN groupadd -g 10001 appgroup && \
    useradd -u 10001 -g appgroup -s /sbin/nologin appuser

WORKDIR /app

# On copie uniquement les librairies compilées depuis le Stage 1
COPY --from=builder /install /usr/local
# On copie uniquement le code de l'app
COPY main.py .

# On passe sur l'utilisateur non-root
USER 10001

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]