from pymongo import MongoClient

username = "admin"
password = "YZ5zOqLyC5o6HwfW"

uri = f"mongodb+srv://{username}:{password}@cluster0.ggkj0hf.mongodb.net/?retryWrites=true&w=majority"

client = MongoClient(uri)

db = client["CVE_DB"]
collection = db["cves_db"]

print("Mongo Connected")


def save_cve(cve_id, title=None, description=None):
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