import tkinter as tk
from tkinter import ttk, messagebox, font
from datetime import datetime, date
import re
from database import DatabaseManager
from customer_interface import CustomerInterface
from driver_interface import DriverInterface
from admin_interface import AdminInterface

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
        
        # Initialize interface modules
        self.customer_interface = None
        self.driver_interface = None
        self.admin_interface = None
        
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
Customer: username='Brezzy', password='password123'
Driver: username='Nabin', password='driver123'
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
            
            # Initialize interface modules with current user context
            self.customer_interface = CustomerInterface(self)
            self.driver_interface = DriverInterface(self)
            self.admin_interface = AdminInterface(self)
            
            # Route to appropriate dashboard
            if user['role'] == 'customer':
                self.customer_interface.show_customer_dashboard()
            elif user['role'] == 'driver':
                self.driver_interface.show_driver_dashboard()
            elif user['role'] == 'admin':
                self.admin_interface.show_admin_dashboard()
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
    
    def logout(self):
        """Handle user logout"""
        self.current_user = None
        self.customer_interface = None
        self.driver_interface = None
        self.admin_interface = None
        messagebox.showinfo("Logged Out", "You have been logged out successfully! 👋")
        self.show_login_screen()
    
    def run(self):
        """Start the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = TaxiBookingApp()
    app.run()
