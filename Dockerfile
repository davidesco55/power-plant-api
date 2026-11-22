
# 1. Python image
FROM python:3.12-slim

# 2. Wokr directory within the container
WORKDIR /app

# 3. Project configuration
COPY pyproject.toml .

# 4. Install dependencies
RUN pip install --no-cache-dir .

# 5. Copy application code
COPY api/ ./api/
COPY schemas/ ./schemas/
COPY service/ ./service/
COPY main.py .

# 6. Applicaction port exposure
EXPOSE 8888

# 7. Expose the app
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8888"]
