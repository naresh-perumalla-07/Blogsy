import os

from dotenv import load_dotenv
from pymongo import MongoClient
from pymongo.collection import Collection
from pymongo.database import Database


load_dotenv()

_client: MongoClient | None = None
_database: Database | None = None


def get_database() -> Database | None:
    global _client, _database
    if _database is not None:
        return _database

    mongodb_uri = os.getenv("MONGODB_URI")
    if not mongodb_uri:
        return None

    _client = MongoClient(mongodb_uri, serverSelectionTimeoutMS=5000)
    _database = _client.get_default_database()
    return _database


def get_collection(name: str) -> Collection | None:
    database = get_database()
    if database is None:
        return None
    return database[name]


def close_mongo() -> None:
    global _client, _database
    if _client is not None:
        _client.close()
    _client = None
    _database = None
