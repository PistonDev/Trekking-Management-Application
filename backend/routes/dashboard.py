from .route import *
from backend.models.idb import TABLES
from backend.cache import cache
from backend.tasks.send_email import send_email

import json

class Admin(IRoute):
    def __init__(self):
        super().__init__("admin")
        self.users = TABLES["Users"]
        self.treks = TABLES["Treks"]
        self.bookings = TABLES["Bookings"]
        self.assigned = TABLES["Assigned"]

        @self.bp.route('/admin', methods = ['GET', 'POST'])
        def admin():
            return render_template("admin.html")

        @self.bp.route('/admin/data')
        def data():
            cached = cache.get("admin_data")

            if cached:
                return jsonify(json.loads(cached))

            data = {
                "total_treks"       :       self.treks.count_treks(),
                "total_trekkers"    :       self.users.count_users_by_role("user"),
                "total_staffs"      :       self.users.count_users_by_role("staff"),
                "total_bookings"    :       self.bookings.count_bookings(),
                "treks"             :       self.treks.get_treks(),
                "trekkers"          :       self.users.get_users_by_role("user"),
                "staffs"            :       self.users.get_users_by_role("staff"),
                "bookings_info"     :       self.bookings.get_bookings_info(),
            }

            cache.setex("admin_data", 60, json.dumps(data))

            return jsonify(data)

        @self.bp.route('/admin/create_trek', methods = ['GET', 'POST'])
        def create_trek():
            if request.method == "GET":
                return render_template("trek.html")

            if request.method == "POST":
                data = request.get_json()

                name = data["name"]
                location = data["location"]
                difficulty = data["difficulty"]
                start_date = data["start_date"]

                try:
                    duration = int(data["duration"])
                    slots = int(data["slots"])
                except:
                    return jsonify({"success": False})

                if (name != "" and location != "" and duration > 0 and slots > 0):
                    self.treks.insert_trek(name, location, duration, difficulty, slots, start_date)
                    cache.delete("admin_data")

                    return jsonify({"success" : True})
                else:
                    return jsonify({"success": False})

        @self.bp.route('/admin/toggle_blacklist', methods = ['GET'])
        def toggle_blacklist():
            status = request.args.get('status', type = int)
            uid = request.args.get('id', type = int)

            self.users.update_user_status(status, uid)
            cache.delete("admin_data")

            return jsonify({
                "success"   : True,
                "staffs"    : self.users.get_users_by_role("staff"),
                "trekkers"  : self.users.get_users_by_role("user")
                })

        @self.bp.route('/admin/assign_trek', methods = ['GET', 'POST'])
        def assign_trek():
            if request.method == 'GET':
                uid = request.args.get('id', type = int)
                open_treks = self.treks.get_open_to_join_treks()
                return render_template("treks.html", uid = uid, treks = open_treks)

            if request.method == 'POST':
                data = request.get_json()

                try:
                    uid = int(data["UID"])
                    tid = int(data["TID"])

                    user = self.users.get_user_by_id(uid)
                    trek = self.treks.get_trek(tid)

                except:
                    return jsonify({"success": False})

                self.assigned.insert(uid, tid)
                cache.delete("admin_data")

                send_email.delay(
                    user["EMAIL"],
                    "Assigned Trek!",
                    f"You have been honoured to be assigned a trek {trek["NAME"]} by your Admin himself."
                )

            return jsonify({"success": True })

        @self.bp.route('/admin/close_trek', methods = ['GET'])
        def close_trek():
            tid = request.args.get('id', type = int)

            self.treks.update_trek_status(1, tid)
            self.bookings.close_bookings_for_trek(tid)
            cache.delete("admin_data")

            return jsonify({
                "success"       : True,
                "treks"         : self.treks.get_treks(),
                "bookings_info" : self.bookings.get_bookings_info()
            })

class Staff(IRoute):
    def __init__(self):
        super().__init__("staff")
        self.users = TABLES["Users"]
        self.treks = TABLES["Treks"]
        self.bookings = TABLES["Bookings"]
        self.assigned = TABLES["Assigned"]

        @self.bp.route('/staff', methods = ['GET', 'POST'])
        def staff():
            return render_template("staff.html")

        @self.bp.route('/staff/data')
        def data():
            UID = session.get('UID')
            user = self.users.get_user_by_id(UID)

            return jsonify({
                "total_assignedTreks"   : self.assigned.count_assigned_treks_by_staff_id(UID),
                "ongoing_assignedTreks" : self.assigned.count_ongoing_assigned_treks_by_staff_id(UID),
                "total_participants"    : self.assigned.count_all_participants_by_staff_id(UID),

                "assigned_treks"        : self.assigned.get_assigned_treks_by_staff_id(UID),

                "profile"               :          {
                    "name"              :       user["NAME"],
                    "email"             :       user["EMAIL"],
                    "contact"           :       user["CONTACT"]
                }
            })

        @self.bp.route('/staff/ask_trek', methods = ['GET'])
        def ask_trek():
            TID = request.args.get("tid", type = int)
            return render_template("update.html", update_trek = self.treks.get_trek(TID))

        @self.bp.route('/staff/update_trek', methods = ['POST'])
        def update_trek():
            data = request.get_json()

            try:
                tid = int(data["TID"])
                status = int(data["STATUS"])
            except:
                return jsonify({"success" : False})

            trek = self.treks.get_trek(tid)

            if trek["STATUS"] == 0:
                return jsonify({"success": False})

            if status not in (2, 3):
                return jsonify({"success": False})

            self.treks.update_trek_status(status, tid)
            cache.delete("admin_data")

            return jsonify({"success": True})

        @self.bp.route('/staff/participants', methods = ['GET'])
        def participants():
            UID = session.get('UID')
            TID = request.args.get("tid", type = int)

            if TID is None:
                return jsonify({"success" : False})

            participants = self.assigned.get_trek_participants(UID, TID)

            return jsonify({
                "success" : True,
                "participants": participants
            })

        @self.bp.route('/staff/profile', methods = ['POST'])
        def profile():
            profile = request.get_json()["profile"]
            UID = session.get('UID')

            name = profile["name"]
            email = profile["email"]
            contact = profile["contact"]

            if (name != "" and email != "" and contact != ""):
                self.users.update_user_profile(name, email, contact, UID)
                cache.delete("admin_data")

                return jsonify({
                    "success" : True,

                    "profile" : {
                        "name"      : name,
                        "email"     : email,
                        "contact"   : contact
                    }}) 
            else:
                return jsonify({"success": False}) 

class Trekker(IRoute):
    def __init__(self):
        super().__init__("trekker")
        self.users = TABLES["Users"]
        self.treks = TABLES["Treks"]
        self.bookings = TABLES["Bookings"]

        @self.bp.route('/trekker', methods = ['GET'])
        def trekker():
            return render_template("trekker.html")

        @self.bp.route('/trekker/data')
        def data():
            UID = session.get('UID')
            user = self.users.get_user_by_id(UID)

            return jsonify({
                "myBookings"        :       self.bookings.count_bookings_for_user(UID),
                "myBookings_info"   :       self.bookings.get_user_bookings_info(UID),
                "booked_trek_ids"   :       self.bookings.get_user_booked_trek_ids(UID),

                "available_treks"   :       self.treks.get_open_to_join_treks(),
                "booked_treks"      :       self.bookings.get_user_booked_treks(UID),
                "history_treks"     :       self.bookings.get_user_history_treks(UID),

                "profile"           :       {
                    "name"          :       user["NAME"],
                    "email"         :       user["EMAIL"],
                    "contact"       :       user["CONTACT"]
                }
            })

        @self.bp.route('/trekker/book', methods = ['POST'])
        def book():
            data = request.get_json()
            UID = session.get('UID')

            try:
                TID = int(data["TID"])
            except:
                return jsonify({"success" : False})

            trek = self.treks.get_trek(TID)

            if trek["STATUS"] != 0:
                return jsonify({"success": False})

            if self.bookings.booking_exists(UID, TID):
                return jsonify({"success": False})

            if trek["SLOTS"] > 0:
                self.bookings.book(UID, TID)
                self.treks.update_trek_slots(int(trek["SLOTS"]) - 1, TID)
                cache.delete("admin_data")

                return jsonify({"success" : True})

            return jsonify({"success" : False})

        @self.bp.route('/trekker/unbook', methods = ['POST'])
        def unbook():
            data = request.get_json()
            UID = session.get('UID')

            try:
                TID = int(data["TID"])
            except:
                return jsonify({"success" : False})

            trek = self.treks.get_trek(TID)

            if trek["STATUS"] != 0:
                return jsonify({"success": False})

            if not self.bookings.booking_exists(UID, TID):
                return jsonify({"success": False})

            if trek["SLOTS"] >= 0:
                self.bookings.cancel_trek(UID, TID)
                self.treks.update_trek_slots(int(trek["SLOTS"]) + 1, TID)
                cache.delete("admin_data")

                return jsonify({"success" : True})

            return jsonify({"success" : False})

        @self.bp.route('/trekker/profile', methods = ['POST'])
        def profile():
            profile = request.get_json()["profile"]
            UID = session.get('UID')

            name = profile["name"]
            email = profile["email"]
            contact = profile["contact"]

            if (name != "" and email != "" and contact != ""):
                self.users.update_user_profile(name, email, contact, UID)
                cache.delete("admin_data")

                return jsonify({
                    "success" : True,

                    "profile" : {
                        "name"      : name,
                        "email"     : email,
                        "contact"   : contact
                    }
                     }) 
            else:
                return jsonify({"success": False})           