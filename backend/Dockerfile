FROM python:3.12-alpine
WORKDIR /app
COPY app.py .
RUN adduser -D appuser
USER appuser
CMD ["python", "app.py"]
