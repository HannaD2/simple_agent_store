FROM python:3.13-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install --no-cache-dir psycopg2-binary bcrypt

COPY . .

EXPOSE 7860

ENV DATABASE_URL=postgresql://biz_user:biz_password@db:5432/biz_db

CMD ["python", "run_ui.py"]
