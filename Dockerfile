FROM python:3.11-slim
WORKDIR /app
COPY . .
ENV PORT=8765 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
EXPOSE 8765
RUN useradd --create-home gamebook
USER gamebook
CMD ["python", "server.py"]
