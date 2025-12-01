"""
Clear all sample data from the database while preserving admin login
"""

from database import DatabaseManager

def clear_sample_data():
    """Clear all data except admin user"""
    db = DatabaseManager()
    conn = db.get_connection()
    cursor = conn.cursor()
    
    print("🧹 Clearing sample data from Taxi Booking System...")
    
    # Get admin user ID first
    cursor.execute("SELECT id FROM users WHERE role = 'admin'")
    admin_result = cursor.fetchone()
    admin_id = admin_result[0] if admin_result else None
    
    if not admin_id:
        print("⚠️  No admin user found! Creating default admin...")
        admin_password = db.hash_password("admin123")
        cursor.execute('''
            INSERT INTO users (username, password, role, name, phone, email)
            VALUES (?, ?, 'admin', 'System Administrator', '1234567890', 'admin@taxi.com')
        ''', ("admin", admin_password))
        admin_id = cursor.lastrowid
        print("✅ Default admin created")
    
    # Clear all bookings
    cursor.execute("DELETE FROM bookings")
    bookings_deleted = cursor.rowcount
    print(f"🗑️  Deleted {bookings_deleted} bookings")
    
    # Clear all users except admin
    cursor.execute("DELETE FROM users WHERE role != 'admin'")
    users_deleted = cursor.rowcount
    print(f"🗑️  Deleted {users_deleted} non-admin users")
    
    # Reset auto-increment counters
    cursor.execute("DELETE FROM sqlite_sequence WHERE name IN ('users', 'bookings')")
    
    # Update admin ID to 1 if needed
    if admin_id != 1:
        cursor.execute("UPDATE users SET id = 1 WHERE role = 'admin'")
        cursor.execute("UPDATE sqlite_sequence SET seq = 1 WHERE name = 'users'")
        print("✅ Reset admin ID to 1")
    
    conn.commit()
    conn.close()
    
    print("\n🎉 Database cleanup completed!")
    print("📊 Current state:")
    print("   • Admin user: preserved")
    print("   • All bookings: cleared")
    print("   • All customers: cleared")
    print("   • All drivers: cleared")
    print("\n🔐 Admin login credentials:")
    print("   Username: admin")
    print("   Password: admin123")
    print("\n💡 You can now:")
    print("   • Login as admin to manage the system")
    print("   • Register new customers through the login screen")
    print("   • Register new drivers through admin panel")

if __name__ == "__main__":
    clear_sample_data()
