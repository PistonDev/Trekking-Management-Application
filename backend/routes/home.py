from .route import *

class Home(IRoute):
    def __init__(self):
        super().__init__("home")

        @self.bp.route('/')
        def home():
            return render_template("home.html")