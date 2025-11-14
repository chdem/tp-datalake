from io import BytesIO
import time

from minio import Minio
from cleaner import clean_customers
from connector import ClientMinio

BRONZE_BUCKET = "bronze"
SILVER_BUCKET = "silver"

def parse_data_from_bronze():

    client = ClientMinio.client()

    last_customer = ""
    last_clicks = ""
    last_orders = ""
    
    while True:
        last_customer = map_to_silver(client, "customers/", last_customer, clean_customers)
        # last_clicks = map_to_silver(client, "clicks/", last_clicks, lambda x :x)
        # last_orders = map_to_silver(client, "orders/", last_orders, lambda x :x)


def map_to_silver(client: Minio, prefix, last_element, function):
    
    print(f"Nouveau batch de nettoyage {prefix}")

    files = client.list_objects(bucket_name=BRONZE_BUCKET, prefix=prefix)
    counter = 0

    for f in files:
        try:

            if f.object_name < last_element: #j'utilise le pattern du nom et je fais une comparaison alpha numérique - pas réussi à trouver de metadata
                continue

            cleaned_object = function(
                BytesIO(
                    client.get_object(BRONZE_BUCKET, f.object_name).read())
                    )
            
            print(f"Upload {f.object_name}: {len(cleaned_object)} bytes")


            client.put_object(
                SILVER_BUCKET, 
                new_name(f.object_name), 
                BytesIO(cleaned_object), 
                len(cleaned_object), 
                content_type="text/csv")
            
            counter+=1
            last_element = f.object_name

        except Exception as e:
            print(f"Erreur sur {f.object_name} {e}")

    print(f"{time.strftime("%H:%M:%S", time.localtime())} - {counter} fichiers {prefix} nettoyés")

    time.sleep(10)
    return last_element


def new_name(str):
    split = str.split("_")
    return f"{split[0]}_clean_{split[1]}"







