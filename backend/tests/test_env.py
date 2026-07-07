import os
from dotenv import load_dotenv

load_dotenv()

print("TOKEN:", os.getenv("INSTAGRAM_ACCESS_TOKEN"))
print("ACCOUNT:", os.getenv("INSTAGRAM_ACCOUNT_ID"))