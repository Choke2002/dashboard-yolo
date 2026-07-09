import os
from dotenv import load_dotenv

load_dotenv("/home/azureuser/projects/dashboard/.env")

ADMIN_USER = os.getenv("ADMIN_USER", "admin")
ADMIN_PASS_HASH = os.getenv("ADMIN_PASS_HASH")
SECRET_KEY = os.getenv("SECRET_KEY", "change-this-secret-key")
