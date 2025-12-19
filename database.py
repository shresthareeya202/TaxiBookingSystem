import sqlite3
from datetime import datetime, timedelta

# [OOP] Encapsulation: The Database class bundles data connection logic 
# and methods (functions) that operate on that data into a single unit.
class Database:
    def __init__(self, db_name="taxi_booking.db"):
        self.db_name = db_name
        self.create_tables()
        self.seed_data()

    def get_connection(self):
        return sqlite3.connect(self.db_name)

    def create_tables(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Users Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT UNIQUE NOT NULL,
                    password TEXT NOT NULL,
                    role TEXT NOT NULL, -- 'customer', 'driver', 'admin'
                    address TEXT,
                    phone TEXT
                )
            """)

            # Bookings Table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    customer_id INTEGER NOT NULL,
                    driver_id INTEGER,
                    pickup_loc TEXT NOT NULL,
                    dropoff_loc TEXT NOT NULL,
                    booking_date TEXT NOT NULL, -- YYYY-MM-DD
                    booking_time TEXT NOT NULL, -- HH:MM
                    status TEXT DEFAULT 'Pending', -- 'Pending', 'Assigned', 'Completed', 'Cancelled'
                    FOREIGN KEY(customer_id) REFERENCES users(id),
                    FOREIGN KEY(driver_id) REFERENCES users(id)
                )
            """)
            conn.commit()

    def seed_data(self):
        """Seed initial admin and drivers if they don't exist."""
        if not self.get_user_by_email("admin@taxi.com"):
            self.add_user("Admin User", "admin@taxi.com", "admin123", "admin", "HQ", "000")
        
        if not self.get_user_by_email("driver1@taxi.com"):
            self.add_user("John Driver", "driver1@taxi.com", "pass123", "driver", "Station 1", "111")
            self.add_user("Jane Driver", "driver2@taxi.com", "pass123", "driver", "Station 2", "222")

    def add_user(self, name, email, password, role, address, phone):
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO users (name, email, password, role, address, phone)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (name, email, password, role, address, phone))
                conn.commit()
                return True
        except sqlite3.IntegrityError:
            return False

    def get_user_by_email(self, email):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
            return cursor.fetchone()

    def check_login(self, email, password):
        user = self.get_user_by_email(email)
        if user and user[3] == password: # In real app, hash passwords!
            return user
        return None

    def create_booking(self, customer_id, pickup, dropoff, date, time):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO bookings (customer_id, pickup_loc, dropoff_loc, booking_date, booking_time)
                VALUES (?, ?, ?, ?, ?)
            """, (customer_id, pickup, dropoff, date, time))
            conn.commit()
            return True

    def get_customer_bookings(self, customer_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM bookings WHERE customer_id = ?", (customer_id,))
            return cursor.fetchall()
    
    def cancel_booking(self, booking_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Only allow cancelling if not completed? Or anytime? Assuming anytime for now.
            cursor.execute("UPDATE bookings SET status = 'Cancelled' WHERE id = ?", (booking_id,))
            conn.commit()

    def get_all_bookings(self):
        """For Admin view"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            # Join with User name for display potentially, but raw data is fine for now
            cursor.execute("SELECT * FROM bookings")
            return cursor.fetchall()

    def get_pending_bookings(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM bookings WHERE status = 'Pending'")
            return cursor.fetchall()

    def get_drivers(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM users WHERE role = 'driver'")
            return cursor.fetchall()

    def check_driver_overlap(self, driver_id, date, time):
        """Check if driver has a booking within 1 hour of the requested time."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT booking_time FROM bookings 
                WHERE driver_id = ? AND booking_date = ? AND status = 'Assigned'
            """, (driver_id, date))
            driver_bookings = cursor.fetchall()
            
            try:
                new_time_obj = datetime.strptime(time, "%H:%M")
            except ValueError:
                new_time_obj = datetime.strptime(time, "%I:%M %p")
            
            for (b_time,) in driver_bookings:
                try:
                    existing_time_obj = datetime.strptime(b_time, "%H:%M")
                except ValueError:
                    existing_time_obj = datetime.strptime(b_time, "%I:%M %p")

                # Assume 1 hour duration
                delta = abs((new_time_obj - existing_time_obj).total_seconds())
                if delta < 3600: # 3600 seconds = 1 hour
                    return True # Overlap exists
            return False

    def assign_driver(self, booking_id, driver_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE bookings 
                SET driver_id = ?, status = 'Assigned' 
                WHERE id = ?
            """, (driver_id, booking_id))
            conn.commit()

    def get_driver_trips(self, driver_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM bookings WHERE driver_id = ?", (driver_id,))
            return cursor.fetchall()
