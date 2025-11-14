FROM python:3.12-alpine

WORKDIR /app

COPY ./cleaner .
COPY requirements_cleaner.txt /app/requirements.txt
COPY .env .

RUN pip install --no-cache-dir -r /app/requirements.txt

CMD ["python", "-u", "main.py"]