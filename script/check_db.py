from mongo_test import collection

for doc in collection.find().limit(10):
    print(doc)