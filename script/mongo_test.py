from urllib.parse import quote_plus

from pymongo import MongoClient
from pymongo.errors import OperationFailure, ServerSelectionTimeoutError

username = "admin"
password = "Du6WJfN0juY8rqXo"

uri = (
    f"mongodb+srv://{quote_plus(username)}:{quote_plus(password)}"
    "@cluster0.ggkj0hf.mongodb.net/?retryWrites=true&w=majority"
)

client = MongoClient(uri, serverSelectionTimeoutMS=5000)

db = client["CVE_DB"]
collection = db["cves_db"]

mongo_ready = False

try:
    client.admin.command("ping")
    mongo_ready = True
    print("Mongo Connected")
except OperationFailure:
    print("Mongo ERROR: authentication failed. Check MongoDB Atlas username/password.")
except ServerSelectionTimeoutError:
    print("Mongo ERROR: cannot reach MongoDB Atlas. Check internet/IP allowlist/cluster URL.")


def save_cve(cve_id, title=None, description=None):
    if not mongo_ready:
        print(f"SKIP {cve_id}: MongoDB is not connected")
        return

    exists = collection.find_one({"cve_id": cve_id})

    if exists:
        print(f"SKIP {cve_id}")
        return

    collection.insert_one({
        "cve_id": cve_id,
        "title": title,
        "description": description
    })

    print(f"SAVED {cve_id}")


def print_recent_cves(limit=10):
    if not mongo_ready:
        print("Cannot read CVEs: MongoDB is not connected")
        return

    for doc in collection.find().limit(limit):
        print(doc)
