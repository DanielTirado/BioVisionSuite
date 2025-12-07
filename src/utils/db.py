import os
from datetime import datetime

try:
    from pymongo import MongoClient
    mongo_ok = True
except:
    print("pymongo no instalado. Solo guardado local.")
    mongo_ok = False


class MongoManager:

    def __init__(self):
        global mongo_ok

        os.makedirs("results", exist_ok=True)
        self.local_log_file = "results/event_log.txt"

        if mongo_ok:
            try:
                self.client = MongoClient("mongodb+srv://admin:admin123@cluster0.mkax6wo.mongodb.net/?appName=Cluster0")
                self.db = self.client["PlataformaMDA"]
                self.col = self.db["logs"]
                print("Mongo conectado.")
            except:
                print("Error conectando a MongoDB.")
                mongo_ok = False

    def log_event(self, user, action, path=None):
        global mongo_ok

        evt = {
            "user": user,
            "action": action,
            "path": path,
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        if mongo_ok:
            try:
                self.col.insert_one(evt)
                return
            except:
                print("Error MongoDB, guardando local.")
                mongo_ok = False

        # Local
        with open(self.local_log_file, "a", encoding="utf-8") as f:
            f.write(str(evt) + "\n")
