import sqlite3

DATABASE_NAME = "TrekkDB"
DATABASE_PATH = "backend/models/"

class IDB:
    def __init__(self):
        self.db_path = DATABASE_PATH + DATABASE_NAME

    def get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

class Relation(IDB):
    def __init__(self, relation_name):
        super().__init__()
        self.r_name = relation_name

    def perform(self, command, params = None):
        conn = self.get_conn()
        cursor = conn.cursor()

        try:
            if not params:
                cursor.execute(command)
            else:
                cursor.execute(command, params)
            conn.commit()

            rows = [dict(row) for row in cursor.fetchall()]
            return rows
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            cursor.close()
            conn.close()

    @property
    def commands(self):
        return {
            "GET ALL"   : f"""SELECT * FROM {self.r_name};""",
            "COUNT"     : f"""SELECT COUNT(*) AS TOTAL FROM {self.r_name};"""
        }

class UsersTB(Relation):
    def __init__(self):
        super().__init__("Users")

    # shared methods

    def user_exists(self, email, pswd):
        return len(self.perform(self.commands["FIND USER"], (email, pswd))) > 0

    def get_user(self, email, password):
        return self.perform(self.commands["FIND USER"], (email, password))[0]

    def get_user_by_id(self, id):
        return self.perform(self.commands["GET USER BY ID"], (id,))[0]

    def update_user_profile(self, name, email, contact, id):
        self.perform(self.commands["UPDATE PROFILE"], (name, email, contact, id))

    def insert_user(self, name, role, email, contact, password):
        self.perform(self.commands["INSERT"], (name, role, email, contact, password))

    # admin methods

    def count_users_by_role(self, role):
        return self.perform(self.commands["COUNT BY ROLE"], (role,))[0]["TOTAL"]

    def get_users_by_role(self, role):
        return self.perform(self.commands["GET ALL BY ROLE"], (role,))

    def update_user_status(self, status, id):
        self.perform(self.commands["UPDATE STATUS"], (status, id))

    def seed(self):
        if not self.user_exists("swastiksnh@gmail.com", "0000"):
            self.perform(self.commands["INSERT"], ("Swastik", "admin", "swastiksnh@gmail.com", 7367079877, "0000"))

    @property
    def commands(self):
        return {
            **super().commands,
            "CREATE" : 
                f"""CREATE TABLE IF NOT EXISTS {self.r_name}   (ID INTEGER PRIMARY KEY AUTOINCREMENT,
                                                                NAME TEXT NOT NULL,
                                                                ROLE TEXT NOT NULL,
                                                                EMAIL TEXT UNIQUE,
                                                                CONTACT TEXT UNIQUE,
                                                                PASSWORD TEXT NOT NULL,
                                                                STATUS INTEGER DEFAULT 0,
                                                                CREATED_ON TEXT DEFAULT CURRENT_TIMESTAMP 
                                                                );""", # 0 -> active 1 -> blacklisted

            # shared commands

            "INSERT" : 
                f"""INSERT INTO {self.r_name} (NAME, ROLE, EMAIL, CONTACT, PASSWORD) VALUES(?, ?, ?, ?, ?);""",

            "FIND USER" :
                f"""SELECT * FROM {self.r_name} WHERE EMAIL = ? AND PASSWORD = ?;""",

            "GET USER BY ID":
                f"""SELECT * FROM {self.r_name} WHERE ID = ?;""",

            "UPDATE PROFILE":
                f"""UPDATE {self.r_name} SET NAME = ?, EMAIL = ?, CONTACT = ? WHERE ID = ?;""",

            # admin commands

            "COUNT BY ROLE":
                f"""SELECT COUNT(*) AS TOTAL FROM {self.r_name} WHERE ROLE = ?;""",

            "GET ALL BY ROLE":
                f"""SELECT * FROM {self.r_name} WHERE ROLE = ?;""",

            "UPDATE STATUS":
                f"""UPDATE {self.r_name} SET STATUS = ? WHERE ID = ?;""",    
        }

class TrekTB(Relation):
    def __init__(self):
        super().__init__("Treks")

    # admin methods
    def count_treks(self):
        return self.perform(self.commands["COUNT"])[0]["TOTAL"]

    def get_treks(self):
        return self.perform(self.commands["GET ALL"])

    def insert_trek(self, name, location, duration, difficulty, slots, start_date):
        self.perform(self.commands["INSERT"], (name, location, duration, difficulty, slots, start_date))

    def update_trek_status(self, status, id):
        self.perform(self.commands["UPDATE STATUS"], (status, id))

    # shared methods
    def get_trek(self, id):
        return self.perform(self.commands["FIND TREK BY ID"], (id,))[0]

    def get_open_to_join_treks(self):
        return self.perform(self.commands["GET OPEN"])

    # trekker
    def update_trek_slots(self, slots, id):
        self.perform(self.commands["UPDATE SLOTS"], (slots, id))

    @property
    def commands(self):
        return {
            **super().commands,
            "CREATE" : 
                f"""CREATE TABLE IF NOT EXISTS {self.r_name} (ID INTEGER PRIMARY KEY AUTOINCREMENT,
                                                              NAME TEXT NOT NULL,
                                                              LOCATION TEXT NOT NULL,
                                                              DURATION INTEGER,
                                                              DIFFICULTY TEXT,
                                                              SLOTS INTEGER NOT NULL,
                                                              STATUS INTEGER DEFAULT 0,                                                          
                                                              START_DATE TEXT DEFAULT CURRENT_TIMESTAMP);""", # Status : 0 -> open to join 1 -> closed to join; 2 -> pending and closed 3 -> completed and closed
            
            # admin methods

            "INSERT" :
                f"""INSERT INTO {self.r_name} (NAME, LOCATION, DURATION, DIFFICULTY, SLOTS, START_DATE) VALUES(?, ?, ?, ?, ?, ?);""",

            "GET ALL":
                f"""SELECT * FROM {self.r_name};""",

            "UPDATE STATUS":
                f"""UPDATE {self.r_name} SET STATUS = ? WHERE ID = ?;""",

            # shared methods

            "FIND TREK BY ID":
                f"""SELECT * FROM {self.r_name} WHERE ID = ?;""",

            "GET OPEN":
                f"""SELECT * FROM {self.r_name} WHERE STATUS = 0;""",

            # trekker methods

            "UPDATE SLOTS":
                f"""UPDATE {self.r_name} SET SLOTS = ? WHERE ID = ?;""" 
        }

class AssignedTB(Relation):
    def __init__(self):
        super().__init__("Assign")

    # admin methods
    def insert(self, uid, tid):
        self.perform(self.commands["INSERT"], (uid, tid))

    # staff methods
    def count_assigned_treks_by_staff_id(self, uid):
        return self.perform(self.commands["COUNT ASSIGNED TREKS BY UID"], (uid,))[0]["TOTAL"]

    def count_ongoing_assigned_treks_by_staff_id(self, uid):
        return self.perform(self.commands["COUNT ONGOING ASSIGNED TREKS BY UID"], (uid,))[0]["TOTAL"]

    def count_all_participants_by_staff_id(self, uid):
        return self.perform(self.commands["COUNT ALL PARTICIPANTS"], (uid,))[0]["TOTAL"]

    def get_assigned_treks_by_staff_id(self, uid):
        rows = self.perform(self.commands["GET ASSIGNED TREKS BY UID"], (uid,))
        return [row for row in rows]

    def get_trek_participants(self, uid, tid):
        rows = self.perform(self.commands["GET PARTICIPANTS BY TID"], (uid, tid))
        return [row for row in rows]       

    @property
    def commands(self):
        return {
            **super().commands,
            "CREATE" :
                f"""CREATE TABLE IF NOT EXISTS {self.r_name} (UID INTEGER NOT NULL,
                                                              TID INTEGER NOT NULL,

                                                              PRIMARY KEY(UID, TID),
                                                              
                                                              FOREIGN KEY (UID) REFERENCES Users(ID) ON DELETE CASCADE,
                                                              FOREIGN KEY (TID) REFERENCES Treks(ID) ON DELETE CASCADE);""",

            # admin commands 

            "INSERT" :
                f"""INSERT OR IGNORE INTO {self.r_name} (UID, TID) VALUES(?, ?);""",

            # staff commands 

            "COUNT ASSIGNED TREKS BY UID" :
                f"""SELECT COUNT(*) AS TOTAL FROM {self.r_name} WHERE UID = ?;""",

            "COUNT ONGOING ASSIGNED TREKS BY UID" :
                f"""SELECT COUNT(*) AS TOTAL 
                    FROM {self.r_name} A
                    JOIN Treks T ON T.ID = A.TID
                    WHERE A.UID = ?
                    AND T.STATUS != 3;""",

            "GET ASSIGNED TREKS BY UID" :
                f"""SELECT T.*
                    FROM Treks T
                    JOIN {self.r_name} A
                    ON T.ID = A.TID
                    WHERE A.UID = ?;""",

            "COUNT ALL PARTICIPANTS" :
                f"""SELECT COUNT(*) AS TOTAL
                    FROM {self.r_name} A
                    JOIN Bookings B ON B.TID = A.TID
                    WHERE A.UID = ?
                    AND B.STATUS == 2;""",

            "GET PARTICIPANTS BY TID" :
                f"""SELECT T.ID AS trek_ID, 
                    T.NAME AS trek_Name, 
                    U.NAME As NAME,
                    U.EMAIL As EMAIL,
                    U.CONTACT As CONTACT
                    FROM {self.r_name} A
                    JOIN Treks T ON T.ID = A.TID
                    JOIN Bookings B ON B.TID = A.TID
                    JOIN Users U ON U.ID = B.UID
                    WHERE A.UID = ?
                    AND A.TID = ?
                    AND B.STATUS == 2;"""
        }

class BookingTB(Relation):
    def __init__(self):
        super().__init__("Bookings")

    # trekker methods
    def book(self, uid, tid):
        self.perform(self.commands["INSERT"], (uid, tid))

    def booking_exists(self, uid, tid):
        rows = self.perform(self.commands["CHECK BOOKING"], (uid, tid))
        return len(rows) == 1        

    def count_bookings_for_user(self, uid):
        return self.perform(self.commands["COUNT BOOKING BY ID"], (uid,))[0]["TOTAL"]

    def get_user_bookings_info(self, uid):
        return self.perform(self.commands["USER BOOKING INFO"], (uid,))

    def get_user_booked_trek_ids(self, uid):
        rows = self.perform(self.commands["FIND BOOKED TREKS ID BY USER ID"], (uid,))
        return [row["TID"] for row in rows]

    def get_user_booked_treks(self, uid):
        rows = self.perform(self.commands["GET USER BOOKED TREKS"], (uid,))
        return [row for row in rows]    

    def cancel_trek(self, uid, tid):
        self.perform(self.commands["CANCEL BY TREK ID"], (uid, tid))

    def get_user_history_treks(self, uid):
        rows = self.perform(self.commands["GET USER HISTORY TREKS"], (uid,))
        return [row for row in rows]   

    # admin methods
    def count_bookings(self):
        return self.perform(self.commands["COUNT"])[0]["TOTAL"]

    def get_bookings_info(self):
        return self.perform(self.commands["EVERY BOOKING INFO"])           

    def get_user_cancelled_treks(self, uid):
        rows = self.perform(self.commands["GET USER CANCELLED TREKS"], (uid,))
        return [row for row in rows]    

    def close_bookings_for_trek(self, tid):
        self.perform(self.commands["CLOSE BOOKINGS BY TID"], (tid,))

    # shared methods
    def update_booking(self, status, id):
        self.perform(self.commands["UPDATE"], (status, id))

    @property
    def commands(self):
        return {
            **super().commands,
            "CREATE" :
            f"""CREATE TABLE IF NOT EXISTS {self.r_name} (ID INTEGER PRIMARY KEY AUTOINCREMENT,
                                                          UID INTEGER NOT NULL,
                                                          TID INTEGER NOT NULL,
                                                          BOOKING_DATE TEXT DEFAULT CURRENT_TIMESTAMP,
                                                          STATUS INTEGER DEFAULT 0,
                                                          
                                                          FOREIGN KEY (UID) REFERENCES Users(ID) ON DELETE CASCADE,
                                                          FOREIGN KEY (TID) REFERENCES Treks(ID) ON DELETE CASCADE);""", # 0 -> open 1 -> closed 2 -> booked 3 -> cancelled
            
            #trekker commands

            "INSERT":
                f"""INSERT INTO {self.r_name} (UID, TID, STATUS) VALUES (?, ?, 2);""",

            "FIND BOOKED TREKS ID BY USER ID":
                f"""SELECT TID FROM {self.r_name} WHERE UID = ? AND STATUS = 2;""",

            "COUNT BOOKING BY ID":
                f"""SELECT COUNT(*) AS TOTAL FROM {self.r_name} WHERE UID = ?;""",

            "CHECK BOOKING":
                f"""SELECT * FROM {self.r_name} WHERE UID = ? AND TID = ? AND STATUS = 2;""",

            "GET USER BOOKED TREKS":
                f"""SELECT T.*
                    FROM {self.r_name} B
                    JOIN Treks T ON B.TID = T.ID
                    WHERE B.UID = ?
                    AND B.STATUS = 2;""",

            "GET USER HISTORY TREKS":
                f"""SELECT T.*,
                        CASE 
                            WHEN B.STATUS = 3 THEN 1
                            ELSE 0
                        END AS CANCELLED
                    FROM {self.r_name} B
                    JOIN Treks T ON B.TID = T.ID
                    WHERE B.UID = ?;""",

            "USER BOOKING INFO":
                f"""SELECT DISTINCT B.ID,
                    U.NAME AS TREKKER_NAME,
                    T.NAME AS TREK_NAME,
                    B.BOOKING_DATE,
                    T.STATUS AS STATUS
                    FROM {self.r_name} B
                    JOIN Users U ON B.UID = U.ID
                    JOIN Treks T ON B.TID = T.ID
                    WHERE U.ID = ?
                    AND B.STATUS = 2;""",          

            "CANCEL BY TREK ID":
                f"""UPDATE {self.r_name} SET STATUS = 3 WHERE UID = ? AND TID = ?;""",

            #admin commands

            "GET USER CANCELLED TREKS":
                f"""SELECT T.*
                    FROM {self.r_name} B
                    JOIN Treks T ON B.TID = T.ID
                    WHERE B.UID = ?
                    AND B.STATUS = 3;""",

            "EVERY BOOKING INFO":
                f"""SELECT B.ID,
                    U.NAME AS TREKKER_NAME,
                    T.NAME AS TREK_NAME,
                    B.BOOKING_DATE,
                    T.STATUS AS TREK_STATUS
                    FROM {self.r_name} B
                    JOIN Users U ON B.UID = U.ID
                    JOIN Treks T ON B.TID = T.ID
                    WHERE B.STATUS = 2;""",

            "CLOSE BOOKINGS BY TID":
                f"""UPDATE {self.r_name} SET STATUS = 1 WHERE TID = ? AND STATUS = 0;""",

            #shared commands

            "UPDATE":
                f"""UPDATE {self.r_name} SET STATUS = ? WHERE ID = ?;"""
        }

TABLES = {
    "Users" : UsersTB(),
    "Treks" : TrekTB(),
    "Bookings" : BookingTB(),
    "Assigned" : AssignedTB()
}