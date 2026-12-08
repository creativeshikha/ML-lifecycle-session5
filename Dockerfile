FROM python:3.12-slim

WORKDIR /app
RUN useradd -m -u 1000 appuser

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=appuser:appuser streamlit_app.py .
COPY --chown=appuser:appuser models/bike_price_v1.joblib models/bike_price_v1.joblib
USER appuser

EXPOSE 7860
CMD ["streamlit", "run", "streamlit_app.py", "--server.address=0.0.0.0", "--server.port=7860", "--server.headless=true"]
