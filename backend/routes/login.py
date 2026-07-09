from .route import *

class Login(IRoute):
    def __init__(self):
        super().__init__("login")

        @self.bp.route('/login', methods = ['POST'])
        def login():
            return "123"
    