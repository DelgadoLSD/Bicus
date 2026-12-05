# Imagem de produção do Bicus (F5), publicada no Render pelo pipeline.
# Mesma versão do Python do CI (.python-version).
FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Só as dependências de produção; a camada fica em cache enquanto o requirements.txt não muda.
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN useradd --create-home bicus && chown -R bicus /app
USER bicus

# O Render informa a porta em $PORT (padrão 10000).
EXPOSE 10000

# O plano gratuito do Render não tem comando de pré-deploy: as migrações e a carga dos dados de
# exemplo rodam aqui, antes do servidor. As duas são idempotentes (não refazem o que já existe).
CMD ["sh", "-c", "flask db upgrade && flask carregar-dados && exec gunicorn wsgi:app --bind 0.0.0.0:${PORT:-10000} --workers 2 --access-logfile -"]
