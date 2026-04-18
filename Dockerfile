FROM python:3.11-alpine

WORKDIR /app

# Dependencias del sistema necesarias para bcrypt y PyMySQL
RUN apk add --no-cache gcc musl-dev libffi-dev

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
