from flask import Flask, session, url_for, redirect, render_template, Blueprint

app = Flask(__name__)
bp = Blueprint()

class App:
    
    @staticmethod
    def update():
        app.run(debug = True)

if __name__ == '__main__':
    App.update()