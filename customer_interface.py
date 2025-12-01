import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date
import re

class CustomerInterface:
    def __init__(self, main_app):
        self.main_app = main_app
        self.root = main_app.root
        self.main_frame = main_app.main_frame
        self.db = main_app.db
        self.current_user = main_app.current_user
    
    def show_customer_dashboard(self):
        """Display customer dashboard"""
        self.main_app.clear_frame()
        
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
    
    def show_booking_form(self):
        """Display booking form"""
        self.main_app.clear_frame()
        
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
        self.main_app.clear_frame()
        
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
        self.main_app.clear_frame()
        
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
        self.main_app.clear_frame()
        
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
