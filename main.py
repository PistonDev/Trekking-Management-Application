from flask import Flask
from backend.routes import cred, home, dashboard
from backend.models.idb import TABLES
from dotenv import load_dotenv

import subprocess, os

ROUTES = {
    "home" : home.Home(),
    "cred" : cred.Credentials(),
    "admn" : dashboard.Admin(),
    "user" : dashboard.Trekker(),
    "staf" : dashboard.Staff()
}

class App:
    def __init__(self):
        self.app = Flask(__name__)
        self.app.secret_key = "my-key"

        load_dotenv()

        memurai_path = os.getenv("MEMURAI_PATH")

        self.memurai_process = subprocess.Popen([memurai_path])

        self.celery_process = subprocess.Popen(
            [
                "celery",
                "-A",
                "backend.celery_app",
                "worker",
                "--loglevel=INFO",
                "--pool=solo"
            ]
        )

        self.register_bps()
        self.create_relations()

        TABLES["Users"].seed()

    def register_bps(self):
        for _, obj in ROUTES.items():
            self.app.register_blueprint(obj.get_bp())

    def create_relations(self):
        for _, obj in TABLES.items():
            obj.perform(obj.commands["CREATE"])

    def update(self):
        try:
            self.app.run(debug = True, use_reloader = False)
        except Exception as e:
            raise e
        finally:
            self.celery_process.terminate()
            self.memurai_process.terminate()

if __name__ == '__main__':
    app = App()

    app.update()