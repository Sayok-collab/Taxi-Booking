import tkinter as tk
from tkinter import ttk, messagebox, font
from datetime import datetime, date
import re
from database import DatabaseManager

class TaxiBookingApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🚖 Taxi Booking System")
        self.root.geometry("1000x700")
        self.root.configure(bg='#f0f8ff')
        
        # Initialize database
        self.db = DatabaseManager()
        
        # Current user session
        self.current_user = None
        
        # Configure styles
        self.setup_styles()
        
        # Create main container
        self.main_frame = tk.Frame(self.root, bg='#f0f8ff')
        self.main_frame.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Show login screen initially
        self.show_login_screen()
    
    def setup_styles(self):
        """Setup custom styles for the application"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure custom styles
        style.configure('Title.TLabel', 
                       font=('Arial', 24, 'bold'),
                       background='#f0f8ff',
                       foreground='#2c3e50')
        
        style.configure('Heading.TLabel',
                       font=('Arial', 16, 'bold'),
                       background='#f0f8ff',
                       foreground='#34495e')
        
        style.configure('Custom.TButton',
                       font=('Arial', 12, 'bold'),
                       padding=(20, 10))
        
        style.configure('Login.TButton',
                       font=('Arial', 14, 'bold'),
                       padding=(30, 15))
    
    def clear_frame(self):
        """Clear all widgets from main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def show_login_screen(self):
        """Display the login screen"""
        self.clear_frame()
        
        # Title with taxi emoji
        title_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        title_frame.pack(pady=50)
        
        title_label = ttk.Label(title_frame, text="🚖 TAXI BOOKING SYSTEM 🚖", 
                               style='Title.TLabel')
        title_label.pack()
        
        subtitle_label = ttk.Label(title_frame, text="Your ride, your way!", 
                                  font=('Arial', 14, 'italic'),
                                  background='#f0f8ff',
                                  foreground='#7f8c8d')
        subtitle_label.pack(pady=10)
        
        # Login form
        login_frame = tk.LabelFrame(self.main_frame, text="Login", 
                                   font=('Arial', 16, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=30, pady=30)
        login_frame.pack(pady=30)
        
        # Username
        tk.Label(login_frame, text="Username:", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.username_entry = tk.Entry(login_frame, font=('Arial', 12), width=20)
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Password
        tk.Label(login_frame, text="Password:", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.password_entry = tk.Entry(login_frame, font=('Arial', 12), width=20, show='*')
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # Login button
        login_btn = ttk.Button(login_frame, text="🔐 Login", 
                              command=self.login, style='Login.TButton')
        login_btn.grid(row=2, column=0, columnspan=2, pady=20)
        
        # Register button for customers
        register_btn = ttk.Button(login_frame, text="📝 Register as Customer", 
                                 command=self.show_register_screen, style='Custom.TButton')
        register_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Sample credentials info
        info_frame = tk.Frame(self.main_frame, bg='#e8f4fd', relief='ridge', bd=2)
        info_frame.pack(pady=20, padx=50, fill='x')
        
        info_label = tk.Label(info_frame, text="Sample Login Credentials:", 
                             font=('Arial', 12, 'bold'),
                             bg='#e8f4fd', fg='#2c3e50')
        info_label.pack(pady=5)
        
        credentials_text = """
Admin: username='admin', password='admin123'
Driver: username='driver1', password='driver123' (Register first)
Customer: Register new account or use existing
        """
        
        tk.Label(info_frame, text=credentials_text, 
                font=('Arial', 10),
                bg='#e8f4fd', fg='#34495e',
                justify='left').pack(pady=5)
        
        # Bind Enter key to login
        self.root.bind('<Return>', lambda e: self.login())
        
        # Focus on username entry
        self.username_entry.focus()
    
    def login(self):
        """Handle user login"""
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password!")
            return
        
        user = self.db.authenticate_user(username, password)
        if user:
            self.current_user = user
            messagebox.showinfo("Success", f"Welcome, {user['name']}! 🎉")
            
            # Route to appropriate dashboard
            if user['role'] == 'customer':
                self.show_customer_dashboard()
            elif user['role'] == 'driver':
                self.show_driver_dashboard()
            elif user['role'] == 'admin':
                self.show_admin_dashboard()
        else:
            messagebox.showerror("Error", "Invalid username or password!")
    
    def show_register_screen(self):
        """Display customer registration screen"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="🚖 Customer Registration", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Registration form
        reg_frame = tk.LabelFrame(self.main_frame, text="Create Your Account", 
                                 font=('Arial', 16, 'bold'),
                                 bg='white', fg='#2c3e50',
                                 padx=30, pady=30)
        reg_frame.pack(pady=20)
        
        # Form fields
        fields = [
            ("Full Name:", "name_entry"),
            ("Username:", "reg_username_entry"),
            ("Password:", "reg_password_entry"),
            ("Phone Number:", "phone_entry"),
            ("Email:", "email_entry"),
            ("Address:", "address_entry")
        ]
        
        self.reg_entries = {}
        
        for i, (label_text, entry_name) in enumerate(fields):
            tk.Label(reg_frame, text=label_text, font=('Arial', 12, 'bold'),
                    bg='white', fg='#34495e').grid(row=i, column=0, sticky='e', padx=10, pady=10)
            
            if entry_name == "reg_password_entry":
                entry = tk.Entry(reg_frame, font=('Arial', 12), width=25, show='*')
            elif entry_name == "address_entry":
                entry = tk.Text(reg_frame, font=('Arial', 12), width=25, height=3)
            else:
                entry = tk.Entry(reg_frame, font=('Arial', 12), width=25)
            
            entry.grid(row=i, column=1, padx=10, pady=10)
            self.reg_entries[entry_name] = entry
        
        # Buttons
        btn_frame = tk.Frame(reg_frame, bg='white')
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        register_btn = ttk.Button(btn_frame, text="✅ Register", 
                                 command=self.register_customer, style='Custom.TButton')
        register_btn.pack(side='left', padx=10)
        
        back_btn = ttk.Button(btn_frame, text="⬅️ Back to Login", 
                             command=self.show_login_screen, style='Custom.TButton')
        back_btn.pack(side='left', padx=10)
    
    def register_customer(self):
        """Handle customer registration"""
        # Get form data
        name = self.reg_entries['name_entry'].get().strip()
        username = self.reg_entries['reg_username_entry'].get().strip()
        password = self.reg_entries['reg_password_entry'].get().strip()
        phone = self.reg_entries['phone_entry'].get().strip()
        email = self.reg_entries['email_entry'].get().strip()
        address = self.reg_entries['address_entry'].get('1.0', 'end-1c').strip()
        
        # Validation
        if not all([name, username, password, phone, email]):
            messagebox.showerror("Error", "Please fill in all required fields!")
            return
        
        # Email validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            messagebox.showerror("Error", "Please enter a valid email address!")
            return
        
        # Phone validation
        if not re.match(r'^\d{10}$', phone):
            messagebox.showerror("Error", "Please enter a valid 10-digit phone number!")
            return
        
        # Register user
        user_id = self.db.register_user(username, password, 'customer', name, phone, email, address)
        
        if user_id:
            messagebox.showinfo("Success", "Registration successful! 🎉\nYou can now login with your credentials.")
            self.show_login_screen()
        else:
            messagebox.showerror("Error", "Username already exists! Please choose a different username.")
    
    def show_customer_dashboard(self):
        """Display customer dashboard"""
        self.clear_frame()
        
        # Header
        header_frame = tk.Frame(self.main_frame, bg='#3498db', height=80)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        welcome_label = tk.Label(header_frame, text=f"🚖 Welcome, {self.current_user['name']}!", 
                                font=('Arial', 20, 'bold'),
                                bg='#3498db', fg='white')
        welcome_label.pack(pady=20)
        
        # Main content
        content_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        content_frame.pack(fill='both', expand=True)
        
        # Left panel - Actions
        left_panel = tk.LabelFrame(content_frame, text="Quick Actions", 
                                  font=('Arial', 14, 'bold'),
                                  bg='white', fg='#2c3e50',
                                  padx=20, pady=20)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        
        # Action buttons
        actions = [
            ("🚕 Book New Taxi", self.show_booking_form),
            ("📋 View My Bookings", self.show_customer_bookings),
            ("🔄 Update Booking", self.show_update_booking),
            ("❌ Cancel Booking", self.show_cancel_booking),
            ("🚪 Logout", self.logout)
        ]
        
        for text, command in actions:
            btn = ttk.Button(left_panel, text=text, command=command, 
                           style='Custom.TButton', width=20)
            btn.pack(pady=10, fill='x')
        
        # Right panel - Recent bookings
        right_panel = tk.LabelFrame(content_frame, text="Recent Bookings", 
                                   font=('Arial', 14, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=20, pady=20)
        right_panel.pack(side='right', fill='both', expand=True)
        
        self.load_recent_bookings(right_panel)
    
    def load_recent_bookings(self, parent):
        """Load and display recent bookings"""
        bookings = self.db.get_customer_bookings(self.current_user['id'])
        
        if not bookings:
            no_bookings_label = tk.Label(parent, text="No bookings yet! 🚕\nBook your first ride!", 
                                        font=('Arial', 14),
                                        bg='white', fg='#7f8c8d')
            no_bookings_label.pack(pady=50)
            return
        
        # Create treeview for bookings
        columns = ('ID', 'From', 'To', 'Date', 'Time', 'Status', 'Driver')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=10)
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Insert data
        for booking in bookings[:10]:  # Show only recent 10
            driver_name = booking[6] if booking[6] else "Not Assigned"
            tree.insert('', 'end', values=booking[:6] + (driver_name,))
        
        tree.pack(fill='both', expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
    
    def logout(self):
        """Handle user logout"""
        self.current_user = None
        messagebox.showinfo("Logged Out", "You have been logged out successfully! 👋")
        self.show_login_screen()
    
    def show_booking_form(self):
        """Display booking form"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="🚕 Book Your Taxi", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Booking form
        booking_frame = tk.LabelFrame(self.main_frame, text="Trip Details", 
                                     font=('Arial', 16, 'bold'),
                                     bg='white', fg='#2c3e50',
                                     padx=30, pady=30)
        booking_frame.pack(pady=20)
        
        # Form fields
        tk.Label(booking_frame, text="Pickup Location:", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.pickup_entry = tk.Entry(booking_frame, font=('Arial', 12), width=30)
        self.pickup_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(booking_frame, text="Drop-off Location:", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.dropoff_entry = tk.Entry(booking_frame, font=('Arial', 12), width=30)
        self.dropoff_entry.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(booking_frame, text="Date (YYYY-MM-DD):", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=2, column=0, sticky='e', padx=10, pady=10)
        self.date_entry = tk.Entry(booking_frame, font=('Arial', 12), width=30)
        self.date_entry.insert(0, date.today().strftime('%Y-%m-%d'))
        self.date_entry.grid(row=2, column=1, padx=10, pady=10)
        
        tk.Label(booking_frame, text="Time (HH:MM):", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=3, column=0, sticky='e', padx=10, pady=10)
        self.time_entry = tk.Entry(booking_frame, font=('Arial', 12), width=30)
        self.time_entry.insert(0, datetime.now().strftime('%H:%M'))
        self.time_entry.grid(row=3, column=1, padx=10, pady=10)
        
        # Buttons
        btn_frame = tk.Frame(booking_frame, bg='white')
        btn_frame.grid(row=4, column=0, columnspan=2, pady=20)
        
        book_btn = ttk.Button(btn_frame, text="🚕 Book Taxi", 
                             command=self.book_taxi, style='Custom.TButton')
        book_btn.pack(side='left', padx=10)
        
        back_btn = ttk.Button(btn_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_customer_dashboard, style='Custom.TButton')
        back_btn.pack(side='left', padx=10)
    
    def book_taxi(self):
        """Handle taxi booking"""
        pickup = self.pickup_entry.get().strip()
        dropoff = self.dropoff_entry.get().strip()
        booking_date = self.date_entry.get().strip()
        booking_time = self.time_entry.get().strip()
        
        # Validation
        if not all([pickup, dropoff, booking_date, booking_time]):
            messagebox.showerror("Error", "Please fill in all fields!")
            return
        
        # Date validation
        try:
            datetime.strptime(booking_date, '%Y-%m-%d')
        except ValueError:
            messagebox.showerror("Error", "Please enter date in YYYY-MM-DD format!")
            return
        
        # Time validation
        try:
            datetime.strptime(booking_time, '%H:%M')
        except ValueError:
            messagebox.showerror("Error", "Please enter time in HH:MM format!")
            return
        
        # Check if booking is in the future
        booking_datetime = datetime.strptime(f"{booking_date} {booking_time}", '%Y-%m-%d %H:%M')
        if booking_datetime <= datetime.now():
            messagebox.showerror("Error", "Booking time must be in the future!")
            return
        
        # Create booking
        booking_id = self.db.create_booking(
            self.current_user['id'], pickup, dropoff, booking_date, booking_time
        )
        
        if booking_id:
            messagebox.showinfo("Success", f"Booking created successfully! 🎉\nBooking ID: {booking_id}")
            self.show_customer_dashboard()
        else:
            messagebox.showerror("Error", "Failed to create booking. Please try again.")
    
    def show_customer_bookings(self):
        """Display all customer bookings"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="📋 My Bookings", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Bookings frame
        bookings_frame = tk.LabelFrame(self.main_frame, text="Your Trip History", 
                                      font=('Arial', 16, 'bold'),
                                      bg='white', fg='#2c3e50',
                                      padx=20, pady=20)
        bookings_frame.pack(fill='both', expand=True, pady=20)
        
        # Get bookings
        bookings = self.db.get_customer_bookings(self.current_user['id'])
        
        if not bookings:
            no_bookings_label = tk.Label(bookings_frame, text="No bookings found! 🚕\nBook your first ride!", 
                                        font=('Arial', 16),
                                        bg='white', fg='#7f8c8d')
            no_bookings_label.pack(pady=50)
        else:
            # Create treeview
            columns = ('ID', 'From', 'To', 'Date', 'Time', 'Status', 'Driver')
            tree = ttk.Treeview(bookings_frame, columns=columns, show='headings', height=15)
            
            # Define headings
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            # Insert data
            for booking in bookings:
                driver_name = booking[6] if booking[6] else "Not Assigned"
                tree.insert('', 'end', values=booking[:6] + (driver_name,))
            
            tree.pack(fill='both', expand=True, pady=10)
            
            # Scrollbar
            scrollbar = ttk.Scrollbar(bookings_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side='right', fill='y')
        
        # Back button
        back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_customer_dashboard, style='Custom.TButton')
        back_btn.pack(pady=20)
    
    def show_update_booking(self):
        """Display update booking interface"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="🔄 Update Booking", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Get pending/assigned bookings
        bookings = self.db.get_customer_bookings(self.current_user['id'])
        updatable_bookings = [b for b in bookings if b[5] in ['pending', 'assigned']]
        
        if not updatable_bookings:
            no_bookings_label = tk.Label(self.main_frame, text="No updatable bookings found! 📋", 
                                        font=('Arial', 16),
                                        bg='#f0f8ff', fg='#7f8c8d')
            no_bookings_label.pack(pady=50)
            
            back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                                 command=self.show_customer_dashboard, style='Custom.TButton')
            back_btn.pack(pady=20)
            return
        
        # Selection frame
        select_frame = tk.LabelFrame(self.main_frame, text="Select Booking to Update", 
                                    font=('Arial', 14, 'bold'),
                                    bg='white', fg='#2c3e50',
                                    padx=20, pady=20)
        select_frame.pack(pady=20)
        
        # Booking selection
        self.selected_booking_var = tk.StringVar()
        
        for booking in updatable_bookings:
            booking_text = f"ID: {booking[0]} | {booking[1]} → {booking[2]} | {booking[3]} {booking[4]} | Status: {booking[5]}"
            rb = tk.Radiobutton(select_frame, text=booking_text, 
                               variable=self.selected_booking_var, 
                               value=str(booking[0]),
                               font=('Arial', 11),
                               bg='white', fg='#34495e')
            rb.pack(anchor='w', pady=5)
        
        # Update form (initially hidden)
        self.update_form_frame = tk.LabelFrame(self.main_frame, text="Update Details", 
                                              font=('Arial', 14, 'bold'),
                                              bg='white', fg='#2c3e50',
                                              padx=30, pady=20)
        
        # Form fields
        tk.Label(self.update_form_frame, text="New Pickup Location:", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.update_pickup_entry = tk.Entry(self.update_form_frame, font=('Arial', 12), width=30)
        self.update_pickup_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(self.update_form_frame, text="New Drop-off Location:", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.update_dropoff_entry = tk.Entry(self.update_form_frame, font=('Arial', 12), width=30)
        self.update_dropoff_entry.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(self.update_form_frame, text="New Date (YYYY-MM-DD):", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=2, column=0, sticky='e', padx=10, pady=10)
        self.update_date_entry = tk.Entry(self.update_form_frame, font=('Arial', 12), width=30)
        self.update_date_entry.grid(row=2, column=1, padx=10, pady=10)
        
        tk.Label(self.update_form_frame, text="New Time (HH:MM):", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=3, column=0, sticky='e', padx=10, pady=10)
        self.update_time_entry = tk.Entry(self.update_form_frame, font=('Arial', 12), width=30)
        self.update_time_entry.grid(row=3, column=1, padx=10, pady=10)
        
        # Buttons
        btn_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        btn_frame.pack(pady=20)
        
        show_form_btn = ttk.Button(btn_frame, text="📝 Load Selected Booking", 
                                  command=self.load_booking_for_update, style='Custom.TButton')
        show_form_btn.pack(side='left', padx=10)
        
        update_btn = ttk.Button(btn_frame, text="✅ Update Booking", 
                               command=self.update_booking, style='Custom.TButton')
        update_btn.pack(side='left', padx=10)
        
        back_btn = ttk.Button(btn_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_customer_dashboard, style='Custom.TButton')
        back_btn.pack(side='left', padx=10)
    
    def load_booking_for_update(self):
        """Load selected booking details into update form"""
        booking_id = self.selected_booking_var.get()
        if not booking_id:
            messagebox.showerror("Error", "Please select a booking to update!")
            return
        
        # Find the selected booking
        bookings = self.db.get_customer_bookings(self.current_user['id'])
        selected_booking = None
        for booking in bookings:
            if str(booking[0]) == booking_id:
                selected_booking = booking
                break
        
        if selected_booking:
            # Populate form fields
            self.update_pickup_entry.delete(0, 'end')
            self.update_pickup_entry.insert(0, selected_booking[1])
            
            self.update_dropoff_entry.delete(0, 'end')
            self.update_dropoff_entry.insert(0, selected_booking[2])
            
            self.update_date_entry.delete(0, 'end')
            self.update_date_entry.insert(0, selected_booking[3])
            
            self.update_time_entry.delete(0, 'end')
            self.update_time_entry.insert(0, selected_booking[4])
            
            # Show the form
            self.update_form_frame.pack(pady=20)
    
    def update_booking(self):
        """Handle booking update"""
        booking_id = self.selected_booking_var.get()
        if not booking_id:
            messagebox.showerror("Error", "Please select a booking to update!")
            return
        
        pickup = self.update_pickup_entry.get().strip()
        dropoff = self.update_dropoff_entry.get().strip()
        booking_date = self.update_date_entry.get().strip()
        booking_time = self.update_time_entry.get().strip()
        
        # Validation
        if not all([pickup, dropoff, booking_date, booking_time]):
            messagebox.showerror("Error", "Please fill in all fields!")
            return
        
        # Date and time validation
        try:
            datetime.strptime(booking_date, '%Y-%m-%d')
            datetime.strptime(booking_time, '%H:%M')
        except ValueError:
            messagebox.showerror("Error", "Please enter valid date (YYYY-MM-DD) and time (HH:MM)!")
            return
        
        # Check if booking is in the future
        booking_datetime = datetime.strptime(f"{booking_date} {booking_time}", '%Y-%m-%d %H:%M')
        if booking_datetime <= datetime.now():
            messagebox.showerror("Error", "Booking time must be in the future!")
            return
        
        # Update booking
        success = self.db.update_booking(
            int(booking_id), self.current_user['id'], pickup, dropoff, booking_date, booking_time
        )
        
        if success:
            messagebox.showinfo("Success", "Booking updated successfully! 🎉")
            self.show_customer_dashboard()
        else:
            messagebox.showerror("Error", "Failed to update booking. It may have been cancelled or completed.")
    
    def show_cancel_booking(self):
        """Display cancel booking interface"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="❌ Cancel Booking", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Get cancellable bookings
        bookings = self.db.get_customer_bookings(self.current_user['id'])
        cancellable_bookings = [b for b in bookings if b[5] in ['pending', 'assigned']]
        
        if not cancellable_bookings:
            no_bookings_label = tk.Label(self.main_frame, text="No cancellable bookings found! 📋", 
                                        font=('Arial', 16),
                                        bg='#f0f8ff', fg='#7f8c8d')
            no_bookings_label.pack(pady=50)
            
            back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                                 command=self.show_customer_dashboard, style='Custom.TButton')
            back_btn.pack(pady=20)
            return
        
        # Selection frame
        select_frame = tk.LabelFrame(self.main_frame, text="Select Booking to Cancel", 
                                    font=('Arial', 14, 'bold'),
                                    bg='white', fg='#2c3e50',
                                    padx=20, pady=20)
        select_frame.pack(pady=20)
        
        # Booking selection
        self.cancel_booking_var = tk.StringVar()
        
        for booking in cancellable_bookings:
            booking_text = f"ID: {booking[0]} | {booking[1]} → {booking[2]} | {booking[3]} {booking[4]} | Status: {booking[5]}"
            rb = tk.Radiobutton(select_frame, text=booking_text, 
                               variable=self.cancel_booking_var, 
                               value=str(booking[0]),
                               font=('Arial', 11),
                               bg='white', fg='#34495e')
            rb.pack(anchor='w', pady=5)
        
        # Buttons
        btn_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        btn_frame.pack(pady=20)
        
        cancel_btn = ttk.Button(btn_frame, text="❌ Cancel Selected Booking", 
                               command=self.cancel_booking, style='Custom.TButton')
        cancel_btn.pack(side='left', padx=10)
        
        back_btn = ttk.Button(btn_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_customer_dashboard, style='Custom.TButton')
        back_btn.pack(side='left', padx=10)
    
    def cancel_booking(self):
        """Handle booking cancellation"""
        booking_id = self.cancel_booking_var.get()
        if not booking_id:
            messagebox.showerror("Error", "Please select a booking to cancel!")
            return
        
        # Confirm cancellation
        result = messagebox.askyesno("Confirm Cancellation", 
                                    "Are you sure you want to cancel this booking?")
        if not result:
            return
        
        # Cancel booking
        success = self.db.cancel_booking(int(booking_id), self.current_user['id'])
        
        if success:
            messagebox.showinfo("Success", "Booking cancelled successfully! ✅")
            self.show_customer_dashboard()
        else:
            messagebox.showerror("Error", "Failed to cancel booking. It may have already been completed.")
    
    def show_driver_dashboard(self):
        """Display driver dashboard"""
        self.clear_frame()
        
        # Header
        header_frame = tk.Frame(self.main_frame, bg='#27ae60', height=80)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        welcome_label = tk.Label(header_frame, text=f"🚗 Driver Dashboard - {self.current_user['name']}", 
                                font=('Arial', 20, 'bold'),
                                bg='#27ae60', fg='white')
        welcome_label.pack(pady=20)
        
        # Main content
        content_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        content_frame.pack(fill='both', expand=True)
        
        # Left panel - Actions
        left_panel = tk.LabelFrame(content_frame, text="Driver Actions", 
                                  font=('Arial', 14, 'bold'),
                                  bg='white', fg='#2c3e50',
                                  padx=20, pady=20)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        
        # Action buttons
        actions = [
            ("🗓️ View My Trips", self.show_driver_trips),
            ("🔄 Refresh Trips", lambda: self.show_driver_dashboard()),
            ("🚪 Logout", self.logout)
        ]
        
        for text, command in actions:
            btn = ttk.Button(left_panel, text=text, command=command, 
                           style='Custom.TButton', width=20)
            btn.pack(pady=10, fill='x')
        
        # Right panel - Assigned trips
        right_panel = tk.LabelFrame(content_frame, text="Your Assigned Trips", 
                                   font=('Arial', 14, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=20, pady=20)
        right_panel.pack(side='right', fill='both', expand=True)
        
        self.load_driver_trips(right_panel)
    
    def load_driver_trips(self, parent):
        """Load and display driver trips"""
        trips = self.db.get_driver_trips(self.current_user['id'])
        
        if not trips:
            no_trips_label = tk.Label(parent, text="No trips assigned yet! 🚗\nWait for admin to assign trips.", 
                                     font=('Arial', 14),
                                     bg='white', fg='#7f8c8d')
            no_trips_label.pack(pady=50)
            return
        
        # Create treeview for trips
        columns = ('Trip ID', 'Customer', 'Phone', 'From', 'To', 'Date', 'Time', 'Status')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=12)
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Insert data
        for trip in trips:
            tree.insert('', 'end', values=(trip[0], trip[6], trip[7], trip[1], trip[2], trip[3], trip[4], trip[5]))
        
        tree.pack(fill='both', expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
    
    def show_driver_trips(self):
        """Display detailed driver trips view"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="🗓️ My Assigned Trips", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Trips frame
        trips_frame = tk.LabelFrame(self.main_frame, text="Trip Details", 
                                   font=('Arial', 16, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=20, pady=20)
        trips_frame.pack(fill='both', expand=True, pady=20)
        
        # Get trips
        trips = self.db.get_driver_trips(self.current_user['id'])
        
        if not trips:
            no_trips_label = tk.Label(trips_frame, text="No trips assigned yet! 🚗\nCheck back later for new assignments.", 
                                     font=('Arial', 16),
                                     bg='white', fg='#7f8c8d')
            no_trips_label.pack(pady=50)
        else:
            # Create treeview
            columns = ('Trip ID', 'Customer', 'Phone', 'From', 'To', 'Date', 'Time', 'Status')
            tree = ttk.Treeview(trips_frame, columns=columns, show='headings', height=15)
            
            # Define headings
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            # Insert data
            for trip in trips:
                tree.insert('', 'end', values=(trip[0], trip[6], trip[7], trip[1], trip[2], trip[3], trip[4], trip[5]))
            
            tree.pack(fill='both', expand=True, pady=10)
            
            # Scrollbar
            scrollbar = ttk.Scrollbar(trips_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side='right', fill='y')
        
        # Back button
        back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_driver_dashboard, style='Custom.TButton')
        back_btn.pack(pady=20)
    
    def show_admin_dashboard(self):
        """Display admin dashboard"""
        self.clear_frame()
        
        # Header
        header_frame = tk.Frame(self.main_frame, bg='#e74c3c', height=80)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        welcome_label = tk.Label(header_frame, text=f"👑 Admin Dashboard - {self.current_user['name']}", 
                                font=('Arial', 20, 'bold'),
                                bg='#e74c3c', fg='white')
        welcome_label.pack(pady=20)
        
        # Main content
        content_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        content_frame.pack(fill='both', expand=True)
        
        # Left panel - Actions
        left_panel = tk.LabelFrame(content_frame, text="Admin Actions", 
                                  font=('Arial', 14, 'bold'),
                                  bg='white', fg='#2c3e50',
                                  padx=20, pady=20)
        left_panel.pack(side='left', fill='y', padx=(0, 10))
        
        # Action buttons
        actions = [
            ("📋 View All Bookings", self.show_all_bookings),
            ("🚗 Assign Drivers", self.show_assign_drivers),
            ("👥 Register Driver", self.show_register_driver),
            ("📊 System Statistics", self.show_statistics),
            ("🚪 Logout", self.logout)
        ]
        
        for text, command in actions:
            btn = ttk.Button(left_panel, text=text, command=command, 
                           style='Custom.TButton', width=20)
            btn.pack(pady=10, fill='x')
        
        # Right panel - Recent bookings
        right_panel = tk.LabelFrame(content_frame, text="Recent Bookings", 
                                   font=('Arial', 14, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=20, pady=20)
        right_panel.pack(side='right', fill='both', expand=True)
        
        self.load_admin_bookings(right_panel)
    
    def load_admin_bookings(self, parent):
        """Load and display recent bookings for admin"""
        bookings = self.db.get_all_bookings()
        
        if not bookings:
            no_bookings_label = tk.Label(parent, text="No bookings in the system! 📋", 
                                        font=('Arial', 14),
                                        bg='white', fg='#7f8c8d')
            no_bookings_label.pack(pady=50)
            return
        
        # Create treeview for bookings
        columns = ('ID', 'Customer', 'From', 'To', 'Date', 'Time', 'Status', 'Driver')
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=12)
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=90)
        
        # Insert data (show recent 20)
        for booking in bookings[:20]:
            driver_name = booking[7] if booking[7] else "Not Assigned"
            tree.insert('', 'end', values=booking[:7] + (driver_name,))
        
        tree.pack(fill='both', expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
    
    def show_all_bookings(self):
        """Display all bookings for admin"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="📋 All System Bookings", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Bookings frame
        bookings_frame = tk.LabelFrame(self.main_frame, text="Booking Management", 
                                      font=('Arial', 16, 'bold'),
                                      bg='white', fg='#2c3e50',
                                      padx=20, pady=20)
        bookings_frame.pack(fill='both', expand=True, pady=20)
        
        # Get all bookings
        bookings = self.db.get_all_bookings()
        
        if not bookings:
            no_bookings_label = tk.Label(bookings_frame, text="No bookings in the system! 📋", 
                                        font=('Arial', 16),
                                        bg='white', fg='#7f8c8d')
            no_bookings_label.pack(pady=50)
        else:
            # Create treeview
            columns = ('ID', 'Customer', 'From', 'To', 'Date', 'Time', 'Status', 'Driver')
            tree = ttk.Treeview(bookings_frame, columns=columns, show='headings', height=15)
            
            # Define headings
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            # Insert data
            for booking in bookings:
                driver_name = booking[7] if booking[7] else "Not Assigned"
                tree.insert('', 'end', values=booking[:7] + (driver_name,))
            
            tree.pack(fill='both', expand=True, pady=10)
            
            # Scrollbar
            scrollbar = ttk.Scrollbar(bookings_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side='right', fill='y')
        
        # Back button
        back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_admin_dashboard, style='Custom.TButton')
        back_btn.pack(pady=20)
    
    def show_assign_drivers(self):
        """Display driver assignment interface"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="🚗 Assign Drivers to Bookings", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Get unassigned bookings
        all_bookings = self.db.get_all_bookings()
        unassigned_bookings = [b for b in all_bookings if b[6] == 'pending']
        
        if not unassigned_bookings:
            no_bookings_label = tk.Label(self.main_frame, text="No unassigned bookings! ✅", 
                                        font=('Arial', 16),
                                        bg='#f0f8ff', fg='#7f8c8d')
            no_bookings_label.pack(pady=50)
            
            back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                                 command=self.show_admin_dashboard, style='Custom.TButton')
            back_btn.pack(pady=20)
            return
        
        # Main content frame
        content_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        content_frame.pack(fill='both', expand=True)
        
        # Left panel - Unassigned bookings
        left_panel = tk.LabelFrame(content_frame, text="Unassigned Bookings", 
                                  font=('Arial', 14, 'bold'),
                                  bg='white', fg='#2c3e50',
                                  padx=20, pady=20)
        left_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Booking selection
        self.assign_booking_var = tk.StringVar()
        
        for booking in unassigned_bookings:
            booking_text = f"ID: {booking[0]} | {booking[1]} | {booking[2]} → {booking[3]} | {booking[4]} {booking[5]}"
            rb = tk.Radiobutton(left_panel, text=booking_text, 
                               variable=self.assign_booking_var, 
                               value=str(booking[0]),
                               font=('Arial', 10),
                               bg='white', fg='#34495e',
                               wraplength=400)
            rb.pack(anchor='w', pady=5, fill='x')
        
        # Right panel - Available drivers
        right_panel = tk.LabelFrame(content_frame, text="Available Drivers", 
                                   font=('Arial', 14, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=20, pady=20)
        right_panel.pack(side='right', fill='y')
        
        # Get available drivers
        drivers = self.db.get_available_drivers()
        
        if not drivers:
            no_drivers_label = tk.Label(right_panel, text="No drivers registered!\nRegister drivers first.", 
                                       font=('Arial', 12),
                                       bg='white', fg='#e74c3c')
            no_drivers_label.pack(pady=20)
        else:
            self.assign_driver_var = tk.StringVar()
            
            for driver in drivers:
                driver_text = f"{driver[1]} (ID: {driver[0]})\nPhone: {driver[2]}"
                rb = tk.Radiobutton(right_panel, text=driver_text, 
                                   variable=self.assign_driver_var, 
                                   value=str(driver[0]),
                                   font=('Arial', 10),
                                   bg='white', fg='#34495e')
                rb.pack(anchor='w', pady=10)
        
        # Assign button
        assign_btn = ttk.Button(self.main_frame, text="🔗 Assign Driver to Booking", 
                               command=self.assign_driver_to_booking, style='Custom.TButton')
        assign_btn.pack(pady=20)
        
        # Back button
        back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_admin_dashboard, style='Custom.TButton')
        back_btn.pack(pady=10)
    
    def assign_driver_to_booking(self):
        """Handle driver assignment to booking"""
        booking_id = self.assign_booking_var.get()
        driver_id = self.assign_driver_var.get()
        
        if not booking_id or not driver_id:
            messagebox.showerror("Error", "Please select both a booking and a driver!")
            return
        
        # Assign driver
        success = self.db.assign_driver(int(booking_id), int(driver_id))
        
        if success:
            messagebox.showinfo("Success", "Driver assigned successfully! 🎉")
            self.show_assign_drivers()  # Refresh the view
        else:
            messagebox.showerror("Error", "Failed to assign driver. There might be a scheduling conflict.")
    
    def show_register_driver(self):
        """Display driver registration form"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="👥 Register New Driver", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Registration form
        reg_frame = tk.LabelFrame(self.main_frame, text="Driver Information", 
                                 font=('Arial', 16, 'bold'),
                                 bg='white', fg='#2c3e50',
                                 padx=30, pady=30)
        reg_frame.pack(pady=20)
        
        # Form fields
        fields = [
            ("Full Name:", "driver_name_entry"),
            ("Username:", "driver_username_entry"),
            ("Password:", "driver_password_entry"),
            ("Phone Number:", "driver_phone_entry"),
            ("Email:", "driver_email_entry")
        ]
        
        self.driver_entries = {}
        
        for i, (label_text, entry_name) in enumerate(fields):
            tk.Label(reg_frame, text=label_text, font=('Arial', 12, 'bold'),
                    bg='white', fg='#34495e').grid(row=i, column=0, sticky='e', padx=10, pady=10)
            
            if entry_name == "driver_password_entry":
                entry = tk.Entry(reg_frame, font=('Arial', 12), width=25, show='*')
            else:
                entry = tk.Entry(reg_frame, font=('Arial', 12), width=25)
            
            entry.grid(row=i, column=1, padx=10, pady=10)
            self.driver_entries[entry_name] = entry
        
        # Buttons
        btn_frame = tk.Frame(reg_frame, bg='white')
        btn_frame.grid(row=len(fields), column=0, columnspan=2, pady=20)
        
        register_btn = ttk.Button(btn_frame, text="✅ Register Driver", 
                                 command=self.register_driver, style='Custom.TButton')
        register_btn.pack(side='left', padx=10)
        
        back_btn = ttk.Button(btn_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_admin_dashboard, style='Custom.TButton')
        back_btn.pack(side='left', padx=10)
    
    def register_driver(self):
        """Handle driver registration"""
        # Get form data
        name = self.driver_entries['driver_name_entry'].get().strip()
        username = self.driver_entries['driver_username_entry'].get().strip()
        password = self.driver_entries['driver_password_entry'].get().strip()
        phone = self.driver_entries['driver_phone_entry'].get().strip()
        email = self.driver_entries['driver_email_entry'].get().strip()
        
        # Validation
        if not all([name, username, password, phone, email]):
            messagebox.showerror("Error", "Please fill in all fields!")
            return
        
        # Email validation
        email_pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_pattern, email):
            messagebox.showerror("Error", "Please enter a valid email address!")
            return
        
        # Phone validation
        if not re.match(r'^\d{10}$', phone):
            messagebox.showerror("Error", "Please enter a valid 10-digit phone number!")
            return
        
        # Register driver
        user_id = self.db.register_user(username, password, 'driver', name, phone, email)
        
        if user_id:
            messagebox.showinfo("Success", f"Driver registered successfully! 🎉\nDriver ID: {user_id}")
            self.show_admin_dashboard()
        else:
            messagebox.showerror("Error", "Username already exists! Please choose a different username.")
    
    def show_statistics(self):
        """Display system statistics"""
        self.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="📊 System Statistics", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Statistics frame
        stats_frame = tk.LabelFrame(self.main_frame, text="System Overview", 
                                   font=('Arial', 16, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=30, pady=30)
        stats_frame.pack(pady=20, fill='both', expand=True)
        
        # Get statistics from database
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Total users by role
        cursor.execute("SELECT role, COUNT(*) FROM users GROUP BY role")
        user_stats = cursor.fetchall()
        
        # Booking statistics
        cursor.execute("SELECT status, COUNT(*) FROM bookings GROUP BY status")
        booking_stats = cursor.fetchall()
        
        # Total bookings
        cursor.execute("SELECT COUNT(*) FROM bookings")
        total_bookings = cursor.fetchone()[0]
        
        conn.close()
        
        # Display statistics
        stats_text = "SYSTEM STATISTICS\n" + "="*50 + "\n\n"
        
        # User statistics
        stats_text += "👥 USER STATISTICS:\n"
        user_dict = dict(user_stats)
        stats_text += f"   • Customers: {user_dict.get('customer', 0)}\n"
        stats_text += f"   • Drivers: {user_dict.get('driver', 0)}\n"
        stats_text += f"   • Administrators: {user_dict.get('admin', 0)}\n\n"
        
        # Booking statistics
        stats_text += "📋 BOOKING STATISTICS:\n"
        stats_text += f"   • Total Bookings: {total_bookings}\n"
        booking_dict = dict(booking_stats)
        stats_text += f"   • Pending: {booking_dict.get('pending', 0)}\n"
        stats_text += f"   • Assigned: {booking_dict.get('assigned', 0)}\n"
        stats_text += f"   • Completed: {booking_dict.get('completed', 0)}\n"
        stats_text += f"   • Cancelled: {booking_dict.get('cancelled', 0)}\n\n"
        
        # System health
        stats_text += "🏥 SYSTEM HEALTH:\n"
        pending_count = booking_dict.get('pending', 0)
        if pending_count > 0:
            stats_text += f"   ⚠️  {pending_count} bookings need driver assignment\n"
        else:
            stats_text += "   ✅ All bookings have been processed\n"
        
        # Display in text widget
        text_widget = tk.Text(stats_frame, font=('Courier', 12), 
                             bg='#f8f9fa', fg='#2c3e50',
                             wrap='word', padx=20, pady=20)
        text_widget.insert('1.0', stats_text)
        text_widget.config(state='disabled')  # Make read-only
        text_widget.pack(fill='both', expand=True)
        
        # Scrollbar for text widget
        scrollbar = ttk.Scrollbar(stats_frame, orient='vertical', command=text_widget.yview)
        text_widget.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        # Back button
        back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_admin_dashboard, style='Custom.TButton')
        back_btn.pack(pady=20)
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = TaxiBookingApp()
    app.run()
