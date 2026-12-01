import os
from dotenv import find_dotenv, load_dotenv

print("1. find_dotenv() =", find_dotenv())
print("2. .env 里的值加载前:", os.getenv("API_KEY"))

load_dotenv(find_dotenv())

print("3. .env 里的值加载后:", os.getenv("API_KEY"))
print("4. BASE_URL =", os.getenv("BASE_URL"))
print("5. 不存在的键:", os.getenv("NOT_EXIST"))
print("6. 不存在的键（给默认值）:", os.getenv("NOT_EXIST", "默认值"))