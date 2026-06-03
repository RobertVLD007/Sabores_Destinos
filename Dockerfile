FROM python:3.11-slim

# Variáveis de ambiente úteis
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1
ENV PORT 8080

WORKDIR /app

# Copia o código para o container
COPY . /app/

# Instala as dependências incluindo gunicorn para servidor de produção
RUN pip install --no-cache-dir . gunicorn

# Expõe a porta que o Qovery vai usar
EXPOSE 8080

# Inicia o servidor Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:8080", "--workers", "2", "--threads", "4", "run:app"]
