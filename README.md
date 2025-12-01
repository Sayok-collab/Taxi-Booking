# 🚖 Taxi Booking System

A comprehensive taxi booking system built with Python, Tkinter, and SQLite. This application provides a beautiful and user-friendly interface for customers, drivers, and administrators to manage taxi bookings efficiently.

## ✨ Features

### 🧑‍💼 Customer Features
- **User Registration**: Register with personal details
- **Taxi Booking**: Book taxis with pickup/dropoff locations, date, and time
- **View Bookings**: See all past and current bookings with real-time status updates

### 🚗 Driver Features
- **View Assigned Trips**: See all trips assigned by admin
- **Complete Trips**: Mark assigned trips as completed after drop-off
- **Update Trip Details**: Modify pickup/dropoff locations and times (with customer confirmation)
- **Trip Statistics**: View performance metrics and completion rates
- **Trip Details**: Access customer contact information and trip details
- **Real-time Updates**: Get updated trip assignments

### 👑 Administrator Features
- **View All Bookings**: Monitor all system bookings
- **Driver Assignment**: Assign drivers to customer bookings
- **Driver Registration**: Add new drivers to the system
- **System Statistics**: View comprehensive system analytics
- **Conflict Prevention**: Automatic detection of scheduling conflicts

## 🛠️ Technical Requirements

- **Python 3.7+**
- **Tkinter** (usually comes with Python)
- **SQLite3** (built into Python)

## 🚀 Installation & Setup

1. **Clone or download** the project files to your computer

2. **Navigate to the project directory**:
   ```bash
   cd "Taxi Booking"
   ```

3. **Run the sample data script** (optional but recommended):
   ```bash
   python sample_data.py
   ```

4. **Start the application**:
   ```bash
   python main.py
   ```

## 🔐 Default Login Credentials

### Administrator
- **Username**: `admin`
- **Password**: `admin123`

### Sample Customer (after running sample_data.py)
- **Username**: `john_doe`
- **Password**: `password123`

### Sample Driver (after running sample_data.py)
- **Username**: `driver1`
- **Password**: `driver123`

## 📱 How to Use

### For Customers:
1. **Register**: Click "Register as Customer" on the login screen
2. **Login**: Use your credentials to access the customer dashboard
3. **Book a Taxi**: Click "Book New Taxi" and fill in trip details
4. **Track Bookings**: View your bookings and track their status (pending → assigned → completed)

### For Drivers:
1. **Login**: Use driver credentials (register through admin first)
2. **View Trips**: See all assigned trips with customer details
3. **Contact Customers**: Use provided phone numbers for coordination
4. **Update Trip Details**: Modify trip information if customer requests changes
5. **Complete Trips**: Mark trips as completed after successful drop-off

### For Administrators:
1. **Login**: Use admin credentials
2. **Register Drivers**: Add new drivers to the system
3. **Assign Drivers**: Match drivers to customer bookings
4. **Monitor System**: View statistics and manage all bookings

## 🎨 Design Features

- **Modern UI**: Clean, intuitive interface with emoji icons
- **Color-coded Roles**: Different colors for customer, driver, and admin interfaces
- **Responsive Layout**: Adapts to different screen sizes
- **Data Validation**: Comprehensive input validation and error handling
- **Real-time Updates**: Dynamic content updates without restart

## 🗄️ Database Schema

The system uses SQLite with the following tables:

### Users Table
- `id`: Primary key
- `username`: Unique username
- `password`: Hashed password
- `role`: customer/driver/admin
- `name`: Full name
- `phone`: Contact number
- `email`: Email address
- `address`: Physical address (customers only)

### Bookings Table
- `id`: Primary key
- `customer_id`: Foreign key to users
- `pickup_location`: Starting point
- `dropoff_location`: Destination
- `booking_date`: Trip date
- `booking_time`: Trip time
- `status`: pending/assigned/completed/cancelled
- `driver_id`: Foreign key to users (drivers)

## 🔧 System Architecture

```
main.py              # Main application with GUI
├── TaxiBookingApp   # Main application class
├── Customer UI      # Customer interface methods
├── Driver UI        # Driver interface methods
└── Admin UI         # Administrator interface methods

database.py          # Database management
├── DatabaseManager  # Database operations class
├── User Management  # Authentication & registration
├── Booking System   # Booking CRUD operations
└── Driver Assignment # Assignment logic

sample_data.py       # Test data generation
└── Sample Data      # Creates test users and bookings
```

## 🚨 Error Handling

The system includes comprehensive error handling for:
- **Database Connection Issues**
- **Invalid Input Data**
- **Scheduling Conflicts**
- **Authentication Failures**
- **Data Validation Errors**

## 🔒 Security Features

- **Password Hashing**: SHA256 encryption for all passwords
- **Role-based Access**: Different interfaces for different user types
- **Input Validation**: Prevents SQL injection and invalid data
- **Session Management**: Secure user session handling

## 📊 System Statistics

The admin panel provides insights into:
- **User Counts**: Number of customers, drivers, and admins
- **Booking Statistics**: Status breakdown of all bookings
- **System Health**: Pending assignments and system status

## 🐛 Troubleshooting

### Common Issues:

1. **"No module named tkinter"**:
   - Install tkinter: `sudo apt-get install python3-tk` (Linux)
   - Tkinter comes with Python on Windows/Mac

2. **Database locked error**:
   - Close any other instances of the application
   - Restart the application

3. **Login fails**:
   - Check username/password spelling
   - Run sample_data.py to create test accounts

## 🎯 Future Enhancements

Potential improvements for the system:
- **GPS Integration**: Real-time location tracking
- **Payment System**: Online payment processing
- **Rating System**: Customer and driver ratings
- **Notification System**: SMS/Email notifications
- **Mobile App**: Cross-platform mobile application
- **Advanced Analytics**: Business intelligence dashboard

## 📝 License

This project is created for educational purposes. Feel free to modify and use as needed.

## 🤝 Contributing

This is an educational project. Suggestions and improvements are welcome!

---

**Enjoy your taxi booking system! 🚖✨**
