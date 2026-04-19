FROM python:3.10-slim
WORKDIR /app

# Install dependencies from all components
COPY backend/requirements.txt backend_reqs.txt
COPY dashboard/requirements.txt dashboard_reqs.txt
RUN pip install --no-cache-dir -r backend_reqs.txt -r dashboard_reqs.txt httpx

# Copy all code
COPY . .

# Set environment variables so the dashboard and simulator know where the backend is locally
ENV API_URL=http://127.0.0.1:8000

# Expose the Cloud Run port (which will be used by Streamlit)
EXPOSE 8080

CMD ["python", "start_all.py"]
