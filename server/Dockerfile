FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt requirements-ai.txt ./
RUN pip install --no-cache-dir -r requirements.txt
ARG ENABLE_AI=1
RUN if [ "$ENABLE_AI" = "1" ]; then pip install --no-cache-dir 'torch>=2.6,<3' --index-url https://download.pytorch.org/whl/cpu; fi
COPY main.py neural.py train.py ./
ENV MODEL_PATH=/app/models/active.pt TORCH_THREADS=2
EXPOSE 8000
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000"]
