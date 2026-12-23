FROM python:3.13-alpine
COPY server.py /app/server.py
USER 10001:10001
EXPOSE 8000
ENV PYTHONDONTWRITEBYTECODE=1
ENTRYPOINT ["python", "/app/server.py"]
