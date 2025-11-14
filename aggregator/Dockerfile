FROM python:3.12-alpine

WORKDIR /app

COPY ./aggregator .
COPY requirements_aggregator.txt /app/requirements.txt
COPY .env .

RUN pip install --no-cache-dir -r /app/requirements.txt

CMD ["python", "-u", "main.py"]