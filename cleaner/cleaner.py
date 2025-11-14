from datetime import datetime
import hashlib
import json
from typing import IO
import csv
from io import StringIO

def clean_orders(f: IO[bytes]) -> bytes:

    f.seek(0)
    raw = f.read().decode("utf-8")
    data = json.loads(raw)

    for item in data:

        # existing_order = rows_id_to_check.get(item["order_id"])
        # if existing_order and existing_order > item["order_ts"]:
        #     continue
        # else:
        #     rows_id_to_check[item["order_id"]] = item["order_ts"]
        
        if not item["order_id"] or not item["order_ts"]:
            continue

        if item["quantity"] < 0:
            item["quantity"] = 0

        if item["unit_price"] < 0:
            item["unit_price"] = 0

        item["total_amount"] = item["quantity"] * item["unit_price"]
        
    cleaned = json.dumps(data, indent=2, ensure_ascii=False).encode("utf-8")
    return cleaned


def clean_customers(f: IO[bytes]) -> bytes:

    raw = f.read().decode("utf-8")

    input_buf = StringIO(raw)
    output_buf = StringIO()

    reader = csv.reader(input_buf)
    writer = csv.writer(output_buf)

    next(reader)

    header = ["customer_id", "first_initial", "last_initial", "email_h", "country", "signup_date"]
    writer.writerow(header)

    for row in reader:

        if not row[0] or not check_date(row[0], row[5]):
            continue

        new_row = [ #je dois faire une nouvelle ligne car impossible de modifier, histoire de buffer ?? 
            row[0], 
            initial_letter(row[1]), 
            initial_letter(row[2]),  
            hash_and_cut_mail(row[3]),
            row[4] if row[4] else "NA",
            row[5]
            ]

        writer.writerow(new_row)

    return output_buf.getvalue().encode("utf-8")


def check_date(id: str, date_str: str) -> bool:
    for fmt in ("%Y-%m-%d", "%Y/%m/%d"):
        try:
            datetime.strptime(date_str, fmt)
            return True
        except ValueError:
            continue
    print(f"Format date incompatible {date_str} pour customer {id}")
    return False

def initial_letter(str: str):
    return str[0] if str else ""

def hash_and_cut_mail(email: str):
    return hashlib.sha256(email.encode("utf-8")).hexdigest()[0:8]


