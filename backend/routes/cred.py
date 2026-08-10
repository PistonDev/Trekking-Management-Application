from .route import *
from enum import Enum
from backend.models.idb import TABLES

class From(Enum):
    HOME     = "home"
    LOGIN    = "login"
    REGISTER = "register"

class Credentials(IRoute):
    def __init__(self):
        super().__init__("credentials")
        self.came_from = From.HOME
        self.users = TABLES["Users"]

        @self.bp.route('/login', methods = ['GET', 'POST'])
        def login():
            self.came_from = From.LOGIN
            return render_template("login.html")

        @self.bp.route('/register', methods = ['GET', 'POST'])
        def register():
            self.came_from = From.REGISTER
            return render_template("register.html")

        @self.bp.route('/check_form', methods = ['POST'])
        def check_form():
            if (self.came_from == From.LOGIN):
                email = request.form.get('email')
                psswd = request.form.get('password')

                if not self.users.user_exists(email, psswd):
                    return redirect(url_for(self.get_bp_name() + '.' + self.came_from.value))
                else:
                    user = self.users.get_user(email, psswd)

                    if user["STATUS"] == 1:
                        return "You are blacklisted!"
                    
                    if user["ROLE"] == 'admin':
                        return redirect(url_for('admin.admin'))

                    if user["ROLE"] == 'user':
                        session["UID"] = user["ID"] 
                        return redirect(url_for('trekker.trekker'))

                    if user["ROLE"] == 'staff':
                        session["UID"] = user["ID"]
                        return redirect(url_for('staff.staff'))

            if  (self.came_from == From.REGISTER):
                name = request.form.get('name')
                role = request.form.get('role')
                email = request.form.get('email')
                conct = request.form.get('contact')
                psswd = request.form.get('password')
                rpswd = request.form.get('cpassword')

                if (psswd != rpswd):
                    return redirect(url_for(self.get_bp_name() + '.' + self.came_from.value))

                if self.users.user_exists(email, psswd):
                    return redirect(url_for(self.get_bp_name() + '.' + self.came_from.value))

                self.users.insert_user(name, role, email, conct, psswd)

            return redirect(url_for('home.home'))
    