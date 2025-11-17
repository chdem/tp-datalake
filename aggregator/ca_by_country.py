import csv
from datetime import datetime
from io import BytesIO, StringIO
import json
import time
from connector import ClientMinio
from order_average_kpi import GOLD_BUCKET, SILVER_BUCKET


def ca_by_country():

    while True: 

        print("calcul ca by country")

        client_country = {}
        country_ca = {}

        customer_files = ClientMinio.client().list_objects(bucket_name=SILVER_BUCKET, prefix="customers/")

        client_country = {}
        country_ca = {}
        for f in customer_files:

            rows = ClientMinio.client().get_object(SILVER_BUCKET, f.object_name).read().decode("utf-8")
            input_buf = StringIO(rows)
            reader = csv.reader(input_buf)
            next(reader)

            for row in reader:
                client_country[row[0]] = row[4]
                country_ca[row[4]] = 0


        orders_files = ClientMinio.client().list_objects(bucket_name=SILVER_BUCKET, prefix="orders/")

        for o in orders_files:
            raw = ClientMinio.client().get_object(SILVER_BUCKET, o.object_name).read().decode("utf-8")
            data = json.loads(raw)

            for item in data:
                try: 
                    country = client_country[str(item["customer_id"])]
                    country_ca[country] = country_ca[country] + item["total_amount"]
                except KeyError as ke:
                    pass

            
        print(country_ca)
        save_ca_by_country(country_ca)
    
        time.sleep(10)


def save_ca_by_country(items: dict):
    
    
    raw = json.dumps(items).encode("utf-8")    

    ClientMinio.client().put_object(
        GOLD_BUCKET,
        f"revenue_by_country/revenue_by_country_{now_timestamp()}.json",
        BytesIO(raw),
        len(raw),
        content_type="application/json"
    )

def now_timestamp():
    return datetime.utcnow().strftime("%Y%m%dT%H%M%S")