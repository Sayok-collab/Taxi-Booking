"""
Sample data script to populate the taxi booking system with test data
Run this script to add sample customers, drivers, and bookings
"""

from database import DatabaseManager
from datetime import datetime, timedelta
import random

def create_sample_data():
    """Create sample data for testing the application"""
    db = DatabaseManager()
    
    print("🚖 Creating sample data for Taxi Booking System...")
    
    # Sample customers
    customers = [
        ("Neeraj_patel", "password123", "Neeraj Patel", "9876543210", "neeraj@gmail.com", "Janakpur"),
        ("Brezzy", "password123", "Brezzy Kumar", "9876543211", "brrrrr@gmail.com", "Lahan"),
        ("bob_wilson", "password123", "Bob Wilson", "9876543212", "bob@email.com", "Budanilkantha"),
        ("shrikhala", "password123", "Shrinkhala Khatiwada", "9876543213", "shrikhala@email.com", "Thamel"),
        ("Chalrie", "password123", "Charlie Rai", "9876543214", "charlie@email.com", "Lubhu")
    ]
    
    # Sample drivers
    drivers = [
        ("Dhareyy", "driver123", "Aayush Thapa", "9876543220", "thapa@gmail.com"),
        ("Nabin", "driver123", "Nabin Bhul", "9876543221", "nabinheroho@gmail.com"),
        ("Ranjit", "driver123", "Ranjit Rai", "9876543222", "ranjitho@gmail.com"),
        ("Pujan","driver123", "Pujan Rasaili", "9876543223", "pujan@gmail.com")
    ]
    
    # Register customers
    customer_ids = []
    print("\n👥 Registering sample customers...")
    for username, password, name, phone, email, address in customers:
        user_id = db.register_user(username, password, 'customer', name, phone, email, address)
        if user_id:
            customer_ids.append(user_id)
            print(f"   ✅ Registered customer: {name} (ID: {user_id})")
        else:
            print(f"   ⚠️  Customer {name} already exists")
    
    # Register drivers
    driver_ids = []
    print("\n🚗 Registering sample drivers...")
    for username, password, name, phone, email in drivers:
        user_id = db.register_user(username, password, 'driver', name, phone, email)
        if user_id:
            driver_ids.append(user_id)
            print(f"   ✅ Registered driver: {name} (ID: {user_id})")
        else:
            print(f"   ⚠️  Driver {name} already exists")
    
    # Sample locations
    pickup_locations = [
        "Domestic Terminal", "Labim Mall", "Gongabu Bus Park", "PCPS College",
        "New Road", "NBTC", "PatanHospital", "Hotel Grand Plaza",
        "Lainchaur", "Rangasala"
    ]
    
    dropoff_locations = [
        "Sunrise Apartment", "Hippie Hill", "Bagbazzar", "Sukute Beach Resort",
        "Nagarkot View Hotel", "Lagankhel", "Tokha", "Naxal",
        "Jhamsikhel", "Jumpsikel"
    ]
    
    # Create sample bookings
    print("\n📋 Creating sample bookings...")
    booking_count = 0
    
    # Create bookings for the next 7 days
    base_date = datetime.now().date()
    
    for day_offset in range(7):
        booking_date = base_date + timedelta(days=day_offset)
        
        # Create 2-4 bookings per day
        daily_bookings = random.randint(2, 4)
        
        for _ in range(daily_bookings):
            if customer_ids:  # Only create bookings if we have customers
                customer_id = random.choice(customer_ids)
                pickup = random.choice(pickup_locations)
                dropoff = random.choice(dropoff_locations)
                
                # Random time between 6 AM and 11 PM
                hour = random.randint(6, 23)
                minute = random.choice([0, 15, 30, 45])
                booking_time = f"{hour:02d}:{minute:02d}"
                
                booking_id = db.create_booking(
                    customer_id, pickup, dropoff, 
                    booking_date.strftime('%Y-%m-%d'), booking_time
                )
                
                if booking_id:
                    booking_count += 1
                    print(f"   ✅ Created booking {booking_id}: {pickup} → {dropoff} on {booking_date} at {booking_time}")
    
    # Assign some drivers to bookings
    print("\n🔗 Assigning drivers to some bookings...")
    if driver_ids:
        # Get all pending bookings
        all_bookings = db.get_all_bookings()
        pending_bookings = [b for b in all_bookings if b[6] == 'pending']
        
        # Assign drivers to about 60% of bookings
        bookings_to_assign = random.sample(pending_bookings, min(len(pending_bookings), int(len(pending_bookings) * 0.6)))
        
        assigned_count = 0
        for booking in bookings_to_assign:
            driver_id = random.choice(driver_ids)
            success = db.assign_driver(booking[0], driver_id)
            if success:
                assigned_count += 1
                print(f"   ✅ Assigned driver {driver_id} to booking {booking[0]}")
        
        print(f"\n📊 Assignment Summary: {assigned_count} bookings assigned out of {len(pending_bookings)} pending")
    
    print(f"\n🎉 Sample data creation completed!")
    print(f"   • Customers: {len(customer_ids)}")
    print(f"   • Drivers: {len(driver_ids)}")
    print(f"   • Bookings: {booking_count}")
    print(f"\n🔐 Login credentials:")
    print(f"   Admin: username='admin', password='admin123'")
    print(f"   Sample Customer: username='Brezzy', password='password123'")
    print(f"   Sample Driver: username='Nabin', password='driver123'")

if __name__ == "__main__":
    create_sample_data()
