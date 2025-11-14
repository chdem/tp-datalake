import os
from minio import Minio

    
class ClientMinio:

    instance = None

    @classmethod
    def client(cls):

        endpoint = os.getenv("S3_ENDPOINT")
        access_key = os.getenv("AWS_ACCESS_KEY_ID")
        secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")

        if cls.instance:
            return cls.instance
        else:
            client = Minio(
                endpoint=endpoint,
                access_key=access_key,
                secret_key=secret_key,
                secure=False
            )
            cls.instance = client
            return cls.instance