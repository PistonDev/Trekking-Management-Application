from flask import Blueprint

class IRoute:
    def __init__(self, bp_name):
        self.bp = Blueprint(bp_name, __name__)

    def get_bp(self):
        return self.bp