
import os
from dotenv import load_dotenv

load_dotenv()

secret_token = os.getenv("SECRET_TOKEN")

if secret_token:
    print("SECRET_TOKEN berhasil dibaca.")
else:
    print("SECRET_TOKEN belum diatur.")
