# from dotenv import load_dotenv

# import os


# load_dotenv()

# print("PUBLIC:", os.getenv("LANGFUSE_PUBLIC_KEY")[:12])
# print("SECRET:", os.getenv("LANGFUSE_SECRET_KEY")[:12])
# print("BASE:", os.getenv("LANGFUSE_BASE_URL"))
import os
from dotenv import load_dotenv

load_dotenv()

print(repr(os.getenv("LANGFUSE_BASE_URL")))
print(repr(os.getenv("LANGFUSE_PUBLIC_KEY")))
print(repr(os.getenv("LANGFUSE_SECRET_KEY")))