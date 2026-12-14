FROM python:3.11-alpine

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py .

EXPOSE 5000

ENV APP_MODE=server

CMD ["flask", "--app", "app.py", "run", "--host=0.0.0.0", "--port=5000"]

