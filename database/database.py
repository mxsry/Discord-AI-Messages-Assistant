from pymongo import MongoClient
from config.settings import MONGODB_URI, MONGODB_DATABASE

client = MongoClient(MONGODB_URI, serverSelectionTimeoutMS=8000)
db = client[MONGODB_DATABASE]
collection = db["messages"]

def ping_database():
    client.admin.command("ping")