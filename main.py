from flask import Flask
from backend.routes import cred, home, dashboard
from backend.models.idb import TABLES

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
        self.app.run(debug = True)

if __name__ == '__main__':
    app = App()

    app.update()