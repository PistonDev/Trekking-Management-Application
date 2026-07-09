from flask import Flask, session, url_for, redirect, render_template
from backend.routes import home, login

ROUTES = {
    "home" : home.Home(),
    "login": login.Login()
}

class App:

    def __init__(self):
        self.app = Flask(__name__)

        self.register_bps()

    def register_bps(self):
        for _, obj in ROUTES.items():
            self.app.register_blueprint(obj.get_bp())

    def update(self):
        self.app.run(debug = True)

if __name__ == '__main__':
    app = App()

    app.update()