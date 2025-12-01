import tkinter as tk
from tkinter import ttk, messagebox
import re

class AdminInterface:
    def __init__(self, main_app):
        self.main_app = main_app
        self.root = main_app.root
        self.main_frame = main_app.main_frame
        self.db = main_app.db
        self.current_user = main_app.current_user
    
    def show_admin_dashboard(self):
        """Display admin dashboard"""
        self.main_app.clear_frame()
        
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
            ("👤 Manage Users", self.show_manage_users),
            ("📊 System Statistics", self.show_statistics),
            ("🚪 Logout", self.main_app.logout)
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
        self.main_app.clear_frame()
        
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
        self.main_app.clear_frame()
        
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
        self.main_app.clear_frame()
        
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
    
    def show_manage_users(self):
        """Display user management interface"""
        self.main_app.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="👤 User Management", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Users frame
        users_frame = tk.LabelFrame(self.main_frame, text="System Users", 
                                   font=('Arial', 16, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=20, pady=20)
        users_frame.pack(fill='both', expand=True, pady=20)
        
        # Get all users
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, username, role, name, phone, email, created_at
            FROM users 
            ORDER BY role, name
        ''')
        users = cursor.fetchall()
        conn.close()
        
        if not users:
            no_users_label = tk.Label(users_frame, text="No users found! 👤", 
                                     font=('Arial', 16),
                                     bg='white', fg='#7f8c8d')
            no_users_label.pack(pady=50)
        else:
            # Create treeview
            columns = ('ID', 'Username', 'Role', 'Name', 'Phone', 'Email', 'Created')
            tree = ttk.Treeview(users_frame, columns=columns, show='headings', height=15)
            
            # Define headings
            for col in columns:
                tree.heading(col, text=col)
                tree.column(col, width=120)
            
            # Insert data
            for user in users:
                # Format the created date
                created_date = user[6][:10] if user[6] else "N/A"  # Show only date part
                tree.insert('', 'end', values=user[:6] + (created_date,))
            
            tree.pack(fill='both', expand=True, pady=10)
            
            # Scrollbar
            scrollbar = ttk.Scrollbar(users_frame, orient='vertical', command=tree.yview)
            tree.configure(yscrollcommand=scrollbar.set)
            scrollbar.pack(side='right', fill='y')
            
            # User management info
            info_frame = tk.Frame(self.main_frame, bg='#e8f4fd', relief='ridge', bd=2)
            info_frame.pack(pady=10, padx=20, fill='x')
            
            info_text = """
👤 USER MANAGEMENT NOTES:
• Customers can register themselves through the login screen
• Drivers must be registered by administrators
• User passwords are securely hashed and cannot be viewed
• Contact users directly using their phone numbers or emails
            """
            
            tk.Label(info_frame, text=info_text, 
                    font=('Arial', 10),
                    bg='#e8f4fd', fg='#2c3e50',
                    justify='left').pack(pady=10)
        
        # Back button
        back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_admin_dashboard, style='Custom.TButton')
        back_btn.pack(pady=20)
    
    def show_statistics(self):
        """Display system statistics"""
        self.main_app.clear_frame()
        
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
        
        # Today's bookings
        cursor.execute("SELECT COUNT(*) FROM bookings WHERE booking_date = date('now')")
        today_bookings = cursor.fetchone()[0]
        
        # This week's bookings
        cursor.execute("""
            SELECT COUNT(*) FROM bookings 
            WHERE booking_date >= date('now', 'weekday 0', '-7 days')
            AND booking_date < date('now', 'weekday 0')
        """)
        week_bookings = cursor.fetchone()[0]
        
        # Driver utilization
        cursor.execute("""
            SELECT 
                (SELECT COUNT(DISTINCT driver_id) FROM bookings WHERE driver_id IS NOT NULL) as active_drivers,
                (SELECT COUNT(*) FROM users WHERE role = 'driver') as total_drivers
        """)
        driver_util = cursor.fetchone()
        
        conn.close()
        
        # Display statistics
        stats_text = "TAXI BOOKING SYSTEM STATISTICS\n" + "="*60 + "\n\n"
        
        # User statistics
        stats_text += "👥 USER STATISTICS:\n"
        user_dict = dict(user_stats)
        stats_text += f"   • Customers: {user_dict.get('customer', 0)}\n"
        stats_text += f"   • Drivers: {user_dict.get('driver', 0)}\n"
        stats_text += f"   • Administrators: {user_dict.get('admin', 0)}\n"
        stats_text += f"   • Total Users: {sum(user_dict.values())}\n\n"
        
        # Booking statistics
        stats_text += "📋 BOOKING STATISTICS:\n"
        stats_text += f"   • Total Bookings: {total_bookings}\n"
        stats_text += f"   • Today's Bookings: {today_bookings}\n"
        stats_text += f"   • This Week's Bookings: {week_bookings}\n\n"
        
        stats_text += "📊 BOOKING STATUS BREAKDOWN:\n"
        booking_dict = dict(booking_stats)
        stats_text += f"   • Pending: {booking_dict.get('pending', 0)}\n"
        stats_text += f"   • Assigned: {booking_dict.get('assigned', 0)}\n"
        stats_text += f"   • Completed: {booking_dict.get('completed', 0)}\n"
        stats_text += f"   • Cancelled: {booking_dict.get('cancelled', 0)}\n\n"
        
        # Driver utilization
        stats_text += "🚗 DRIVER UTILIZATION:\n"
        if driver_util[1] > 0:
            utilization_rate = (driver_util[0] / driver_util[1]) * 100
            stats_text += f"   • Active Drivers: {driver_util[0]} / {driver_util[1]}\n"
            stats_text += f"   • Utilization Rate: {utilization_rate:.1f}%\n"
        else:
            stats_text += "   • No drivers registered\n"
        
        # System health
        stats_text += "\n🏥 SYSTEM HEALTH:\n"
        pending_count = booking_dict.get('pending', 0)
        if pending_count > 0:
            stats_text += f"   ⚠️  {pending_count} bookings need driver assignment\n"
        else:
            stats_text += "   ✅ All bookings have been processed\n"
        
        if driver_util[1] == 0:
            stats_text += "   ⚠️  No drivers registered - register drivers to accept bookings\n"
        elif driver_util[0] == 0:
            stats_text += "   ⚠️  No active drivers - assign drivers to bookings\n"
        
        # Recommendations
        stats_text += "\n💡 RECOMMENDATIONS:\n"
        if pending_count > 0:
            stats_text += "   • Assign drivers to pending bookings\n"
        if driver_util[1] < 3:
            stats_text += "   • Consider registering more drivers\n"
        if today_bookings == 0:
            stats_text += "   • Promote the service to get more bookings\n"
        if not any([pending_count > 0, driver_util[1] < 3, today_bookings == 0]):
            stats_text += "   • System is running smoothly! 🎉\n"
        
        # Display in text widget
        text_widget = tk.Text(stats_frame, font=('Courier', 11), 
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
