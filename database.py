import sqlite3
import hashlib
from datetime import datetime
import os

class DatabaseManager:
    def __init__(self, db_name="taxi_booking.db"):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_name)
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table (customers, drivers, admins)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT NOT NULL CHECK (role IN ('customer', 'driver', 'admin')),
                name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                address TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Bookings table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                pickup_location TEXT NOT NULL,
                dropoff_location TEXT NOT NULL,
                booking_date TEXT NOT NULL,
                booking_time TEXT NOT NULL,
                status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'assigned', 'completed', 'cancelled')),
                driver_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES users (id),
                FOREIGN KEY (driver_id) REFERENCES users (id)
            )
        ''')
        
        # Create default admin user if not exists
        cursor.execute("SELECT * FROM users WHERE role = 'admin'")
        if not cursor.fetchone():
            admin_password = self.hash_password("admin123")
            cursor.execute('''
                INSERT INTO users (username, password, role, name, phone, email)
                VALUES (?, ?, 'admin', 'System Administrator', '1234567890', 'admin@taxi.com')
            ''', ("admin", admin_password))
        
        conn.commit()
        conn.close()
    
    def hash_password(self, password):
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def authenticate_user(self, username, password):
        """Authenticate user and return user data if successful"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        hashed_password = self.hash_password(password)
        cursor.execute('''
            SELECT id, username, role, name, phone, email, address
            FROM users 
            WHERE username = ? AND password = ?
        ''', (username, hashed_password))
        
        user = cursor.fetchone()
        conn.close()
        
        if user:
            return {
                'id': user[0],
                'username': user[1],
                'role': user[2],
                'name': user[3],
                'phone': user[4],
                'email': user[5],
                'address': user[6]
            }
        return None
    
    def register_user(self, username, password, role, name, phone, email, address=None):
        """Register a new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            hashed_password = self.hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password, role, name, phone, email, address)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (username, hashed_password, role, name, phone, email, address))
            
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            conn.close()
            return None  # Username already exists
    
    def create_booking(self, customer_id, pickup_location, dropoff_location, booking_date, booking_time):
        """Create a new booking"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO bookings (customer_id, pickup_location, dropoff_location, booking_date, booking_time)
            VALUES (?, ?, ?, ?, ?)
        ''', (customer_id, pickup_location, dropoff_location, booking_date, booking_time))
        
        conn.commit()
        booking_id = cursor.lastrowid
        conn.close()
        return booking_id
    
    def get_customer_bookings(self, customer_id):
        """Get all bookings for a customer"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.id, b.pickup_location, b.dropoff_location, b.booking_date, 
                   b.booking_time, b.status, u.name as driver_name
            FROM bookings b
            LEFT JOIN users u ON b.driver_id = u.id
            WHERE b.customer_id = ?
            ORDER BY b.booking_date DESC, b.booking_time DESC
        ''', (customer_id,))
        
        bookings = cursor.fetchall()
        conn.close()
        return bookings
    
    def get_driver_trips(self, driver_id):
        """Get all assigned trips for a driver"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.id, b.pickup_location, b.dropoff_location, b.booking_date, 
                   b.booking_time, b.status, u.name as customer_name, u.phone as customer_phone
            FROM bookings b
            JOIN users u ON b.customer_id = u.id
            WHERE b.driver_id = ? AND b.status != 'cancelled'
            ORDER BY b.booking_date, b.booking_time
        ''', (driver_id,))
        
        trips = cursor.fetchall()
        conn.close()
        return trips
    
    def get_all_bookings(self):
        """Get all bookings for admin view"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT b.id, u1.name as customer_name, b.pickup_location, b.dropoff_location, 
                   b.booking_date, b.booking_time, b.status, u2.name as driver_name
            FROM bookings b
            JOIN users u1 ON b.customer_id = u1.id
            LEFT JOIN users u2 ON b.driver_id = u2.id
            ORDER BY b.booking_date, b.booking_time
        ''')
        
        bookings = cursor.fetchall()
        conn.close()
        return bookings
    
    def get_available_drivers(self):
        """Get all drivers"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, name, phone FROM users WHERE role = 'driver'
        ''')
        
        drivers = cursor.fetchall()
        conn.close()
        return drivers
    
    def assign_driver(self, booking_id, driver_id):
        """Assign a driver to a booking"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check for conflicts
        cursor.execute('''
            SELECT booking_date, booking_time FROM bookings WHERE id = ?
        ''', (booking_id,))
        booking_info = cursor.fetchone()
        
        if booking_info:
            booking_date, booking_time = booking_info
            
            # Check if driver has conflicting bookings
            cursor.execute('''
                SELECT COUNT(*) FROM bookings 
                WHERE driver_id = ? AND booking_date = ? AND booking_time = ? 
                AND status IN ('assigned', 'pending') AND id != ?
            ''', (driver_id, booking_date, booking_time, booking_id))
            
            conflict_count = cursor.fetchone()[0]
            
            if conflict_count == 0:
                cursor.execute('''
                    UPDATE bookings SET driver_id = ?, status = 'assigned' WHERE id = ?
                ''', (driver_id, booking_id))
                conn.commit()
                conn.close()
                return True
        
        conn.close()
        return False
    
    def cancel_booking(self, booking_id, customer_id):
        """Cancel a booking"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE bookings SET status = 'cancelled' 
            WHERE id = ? AND customer_id = ? AND status IN ('pending', 'assigned')
        ''', (booking_id, customer_id))
        
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        return rows_affected > 0
    
    def update_booking(self, booking_id, customer_id, pickup_location, dropoff_location, booking_date, booking_time):
        """Update a booking"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE bookings 
            SET pickup_location = ?, dropoff_location = ?, booking_date = ?, booking_time = ?, status = 'pending', driver_id = NULL
            WHERE id = ? AND customer_id = ? AND status IN ('pending', 'assigned')
        ''', (pickup_location, dropoff_location, booking_date, booking_time, booking_id, customer_id))
        
        rows_affected = cursor.rowcount
        conn.commit()
        conn.close()
        return rows_affected > 0
