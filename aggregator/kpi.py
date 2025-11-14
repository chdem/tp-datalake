from datetime import datetime
from io import BytesIO
import json
import time

from connector import ClientMinio

SILVER_BUCKET = "silver"
GOLD_BUCKET = "gold"

def average_order_value():

    while True:
        calculate_average_order_amount()
        time.sleep(10)

def calculate_average_order_amount():

    client = ClientMinio.client()

    file_iterator = client.list_objects(bucket_name=SILVER_BUCKET, prefix="orders/")
    files = list(file_iterator)

    total_sum = 0

    for f in files:
        bytes = BytesIO(client.get_object(SILVER_BUCKET, f.object_name).read())
        bytes.seek(0)
        raw = bytes.read().decode("utf-8")
        data = json.loads(raw)

        file_sum = 0

        for item in data:
            file_sum += item["total_amount"]

        total_sum += file_sum
    
    average = round(total_sum / len(files), 2)
    save_average_amount(average, len(files))

def save_average_amount(amount: float, nb_commandes: int):
    
    obj = {"average_amount": amount, "nb_commandes": nb_commandes}
    raw = json.dumps(obj).encode("utf-8")    

    ClientMinio.client().put_object(
        GOLD_BUCKET,
        f"aov/aov_{now_timestamp()}.json",
        BytesIO(raw),
        len(raw),
        content_type="application/json"
    )

def now_timestamp():
    return datetime.utcnow().strftime("%Y%m%dT%H%M%S")
