import tkinter as tk
from tkinter import ttk, messagebox

class DriverInterface:
    def __init__(self, main_app):
        self.main_app = main_app
        self.root = main_app.root
        self.main_frame = main_app.main_frame
        self.db = main_app.db
        self.current_user = main_app.current_user
    
    def show_driver_dashboard(self):
        """Display driver dashboard"""
        self.main_app.clear_frame()
        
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
            ("✅ Complete Trip", self.show_complete_trip),
            ("🔄 Update Trip Details", self.show_update_trip),
            ("📊 Trip Statistics", self.show_trip_statistics),
            ("🔄 Refresh Trips", lambda: self.show_driver_dashboard()),
            ("🚪 Logout", self.main_app.logout)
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
        tree = ttk.Treeview(parent, columns=columns, show='headings', height=10)
        
        # Define headings
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Insert data with color coding for status
        for trip in trips:
            tree.insert('', 'end', values=(trip[0], trip[6], trip[7], trip[1], trip[2], trip[3], trip[4], trip[5]))
        
        tree.pack(fill='both', expand=True, pady=10)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(parent, orient='vertical', command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side='right', fill='y')
        
        # Complete Booking Section - More prominent
        complete_section = tk.LabelFrame(parent, text="✅ Complete Booking", 
                                         font=('Arial', 12, 'bold'),
                                         bg='white', fg='#27ae60',
                                         padx=15, pady=15)
        complete_section.pack(pady=10, fill='x')
        
        # Instructions
        instruction_label = tk.Label(complete_section, 
                                    text="Select a booking from the list above and click 'Complete Booking' to mark it as completed.",
                                    font=('Arial', 10),
                                    bg='white', fg='#34495e',
                                    wraplength=600)
        instruction_label.pack(pady=5)
        
        # Action buttons frame
        action_frame = tk.Frame(complete_section, bg='white')
        action_frame.pack(pady=10)
        
        def complete_booking_from_dashboard():
            """Complete booking from dashboard"""
            selected_item = tree.selection()
            if not selected_item:
                messagebox.showerror("Error", "Please select a booking from the list to complete!")
                return
            
            item_values = tree.item(selected_item[0])['values']
            trip_id = item_values[0]
            customer_name = item_values[1]
            pickup = item_values[3]
            dropoff = item_values[4]
            trip_status = item_values[7]
            
            if trip_status != 'assigned':
                messagebox.showerror("Error", 
                                    f"Only assigned bookings can be completed!\n\n" +
                                    f"Current status: {trip_status.capitalize()}\n" +
                                    f"Please select a booking with 'assigned' status.")
                return
            
            # Enhanced confirmation dialog with booking details
            confirmation_message = f"""
COMPLETE BOOKING CONFIRMATION

Booking Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Booking ID: #{trip_id}
Customer: {customer_name}
Route: {pickup} → {dropoff}
Date & Time: {item_values[5]} at {item_values[6]}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️  IMPORTANT REMINDERS:
• Customer has been safely picked up
• Customer has been safely dropped off at destination
• Trip was completed successfully
• Payment collected (if applicable)
• This action CANNOT be undone

Are you sure you want to mark this booking as COMPLETED?
            """
            
            result = messagebox.askyesno("✅ Confirm Booking Completion", confirmation_message)
            if result:
                success = self.complete_trip(int(trip_id))
                if success:
                    success_message = f"""
✅ BOOKING COMPLETED SUCCESSFULLY!

Booking #{trip_id} has been marked as completed.

Thank you for providing excellent service! 🎉

The customer will see the updated status.
                    """
                    messagebox.showinfo("Success", success_message)
                    self.show_driver_dashboard()  # Refresh dashboard
                else:
                    messagebox.showerror("Error", 
                                        "Failed to complete booking.\n\n" +
                                        "Possible reasons:\n" +
                                        "• Booking may have already been completed\n" +
                                        "• Booking may have been cancelled\n" +
                                        "• Please contact admin if issue persists")
        
        # Prominent Complete Booking button
        complete_btn = tk.Button(action_frame, 
                                text="✅ COMPLETE SELECTED BOOKING", 
                                command=complete_booking_from_dashboard,
                                font=('Arial', 12, 'bold'),
                                bg='#27ae60', fg='white',
                                padx=20, pady=10,
                                relief='raised', bd=3,
                                cursor='hand2')
        complete_btn.pack(side='left', padx=5)
        
        # Count assigned bookings
        assigned_count = sum(1 for trip in trips if trip[5] == 'assigned')
        if assigned_count > 0:
            status_label = tk.Label(action_frame,
                                   text=f"📊 {assigned_count} assigned booking(s) ready to complete",
                                   font=('Arial', 10, 'italic'),
                                   bg='white', fg='#27ae60')
            status_label.pack(side='left', padx=15)
    
    def show_driver_trips(self):
        """Display detailed driver trips view"""
        self.main_app.clear_frame()
        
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
            
            # Quick action buttons for selected trip
            action_frame = tk.Frame(trips_frame, bg='white')
            action_frame.pack(pady=10, fill='x')
            
            def quick_complete():
                """Quick complete selected trip"""
                selected_item = tree.selection()
                if not selected_item:
                    messagebox.showerror("Error", "Please select a trip to complete!")
                    return
                
                item_values = tree.item(selected_item[0])['values']
                trip_id = item_values[0]
                trip_status = item_values[7]
                
                if trip_status != 'assigned':
                    messagebox.showerror("Error", "Only assigned trips can be completed!")
                    return
                
                # Confirm completion
                result = messagebox.askyesno("Confirm Trip Completion", 
                                            f"Mark Trip #{trip_id} as completed?\n\n" +
                                            "⚠️ Only confirm if customer has been successfully dropped off.")
                if result:
                    success = self.complete_trip(int(trip_id))
                    if success:
                        messagebox.showinfo("Success", "Trip marked as completed! 🎉")
                        self.show_driver_trips()  # Refresh view
                    else:
                        messagebox.showerror("Error", "Failed to complete trip.")
            
            complete_btn = ttk.Button(action_frame, text="✅ Complete Selected Trip", 
                                     command=quick_complete, style='Custom.TButton')
            complete_btn.pack(side='left', padx=10)
            
            # Trip instructions
            instructions_frame = tk.Frame(self.main_frame, bg='#e8f4fd', relief='ridge', bd=2)
            instructions_frame.pack(pady=10, padx=20, fill='x')
            
            instructions_text = """
📋 DRIVER INSTRUCTIONS:
• Contact customers using the provided phone numbers
• Arrive at pickup location 5-10 minutes early
• Confirm customer identity before starting the trip
• Drive safely and follow traffic rules
• Use "Complete Trip" button to mark trips as completed after drop-off
            """
            
            tk.Label(instructions_frame, text=instructions_text, 
                    font=('Arial', 10),
                    bg='#e8f4fd', fg='#2c3e50',
                    justify='left').pack(pady=10)
        
        # Back button
        back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_driver_dashboard, style='Custom.TButton')
        back_btn.pack(pady=20)
    
    def show_trip_statistics(self):
        """Display driver trip statistics"""
        self.main_app.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="📊 My Trip Statistics", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Statistics frame
        stats_frame = tk.LabelFrame(self.main_frame, text="Performance Overview", 
                                   font=('Arial', 16, 'bold'),
                                   bg='white', fg='#2c3e50',
                                   padx=30, pady=30)
        stats_frame.pack(pady=20, fill='both', expand=True)
        
        # Get driver statistics
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        # Total trips assigned
        cursor.execute("SELECT COUNT(*) FROM bookings WHERE driver_id = ?", (self.current_user['id'],))
        total_trips = cursor.fetchone()[0]
        
        # Trips by status
        cursor.execute("""
            SELECT status, COUNT(*) FROM bookings 
            WHERE driver_id = ? 
            GROUP BY status
        """, (self.current_user['id'],))
        status_stats = cursor.fetchall()
        
        # Recent trips (last 7 days)
        cursor.execute("""
            SELECT COUNT(*) FROM bookings 
            WHERE driver_id = ? AND booking_date >= date('now', '-7 days')
        """, (self.current_user['id'],))
        recent_trips = cursor.fetchone()[0]
        
        # Upcoming trips (future dates)
        cursor.execute("""
            SELECT COUNT(*) FROM bookings 
            WHERE driver_id = ? AND booking_date >= date('now') AND status = 'assigned'
        """, (self.current_user['id'],))
        upcoming_trips = cursor.fetchone()[0]
        
        conn.close()
        
        # Display statistics
        stats_text = f"DRIVER PERFORMANCE REPORT\n"
        stats_text += f"Driver: {self.current_user['name']}\n"
        stats_text += "="*60 + "\n\n"
        
        # Trip overview
        stats_text += "🚗 TRIP OVERVIEW:\n"
        stats_text += f"   • Total Trips Assigned: {total_trips}\n"
        stats_text += f"   • Recent Trips (Last 7 days): {recent_trips}\n"
        stats_text += f"   • Upcoming Trips: {upcoming_trips}\n\n"
        
        # Status breakdown
        stats_text += "📋 TRIP STATUS BREAKDOWN:\n"
        status_dict = dict(status_stats)
        stats_text += f"   • Assigned: {status_dict.get('assigned', 0)}\n"
        stats_text += f"   • Completed: {status_dict.get('completed', 0)}\n"
        stats_text += f"   • Cancelled: {status_dict.get('cancelled', 0)}\n\n"
        
        # Performance indicators
        stats_text += "📈 PERFORMANCE INDICATORS:\n"
        if total_trips > 0:
            completion_rate = (status_dict.get('completed', 0) / total_trips) * 100
            stats_text += f"   • Completion Rate: {completion_rate:.1f}%\n"
            
            if completion_rate >= 90:
                stats_text += "   • Performance: ⭐⭐⭐⭐⭐ Excellent!\n"
            elif completion_rate >= 75:
                stats_text += "   • Performance: ⭐⭐⭐⭐ Very Good!\n"
            elif completion_rate >= 60:
                stats_text += "   • Performance: ⭐⭐⭐ Good\n"
            else:
                stats_text += "   • Performance: ⭐⭐ Needs Improvement\n"
        else:
            stats_text += "   • No trips completed yet\n"
            stats_text += "   • Performance: 🆕 New Driver\n"
        
        stats_text += "\n💡 TIPS FOR SUCCESS:\n"
        stats_text += "   • Always arrive on time\n"
        stats_text += "   • Maintain good communication with customers\n"
        stats_text += "   • Keep your vehicle clean and well-maintained\n"
        stats_text += "   • Follow all traffic rules and safety guidelines\n"
        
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
                             command=self.show_driver_dashboard, style='Custom.TButton')
        back_btn.pack(pady=20)
    
    def show_complete_trip(self):
        """Display dedicated interface to complete trips"""
        self.main_app.clear_frame()
        
        # Header with title
        header_frame = tk.Frame(self.main_frame, bg='#27ae60', height=60)
        header_frame.pack(fill='x', pady=(0, 20))
        header_frame.pack_propagate(False)
        
        title_label = tk.Label(header_frame, text="✅ COMPLETE TRIP", 
                               font=('Arial', 22, 'bold'),
                               bg='#27ae60', fg='white')
        title_label.pack(pady=15)
        
        # Get assigned trips that can be completed
        trips = self.db.get_driver_trips(self.current_user['id'])
        completable_trips = [t for t in trips if t[5] == 'assigned']
        
        if not completable_trips:
            no_trips_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
            no_trips_frame.pack(fill='both', expand=True, pady=50)
            
            no_trips_label = tk.Label(no_trips_frame, 
                                     text="🚗 No Trips to Complete", 
                                     font=('Arial', 18, 'bold'),
                                     bg='#f0f8ff', fg='#7f8c8d')
            no_trips_label.pack(pady=10)
            
            no_trips_sub = tk.Label(no_trips_frame, 
                                   text="All your trips are already completed or pending assignment.\nCheck back later for new trips!", 
                                   font=('Arial', 12),
                                   bg='#f0f8ff', fg='#95a5a6')
            no_trips_sub.pack(pady=10)
            
            back_btn = ttk.Button(no_trips_frame, text="⬅️ Back to Dashboard", 
                                 command=self.show_driver_dashboard, style='Custom.TButton')
            back_btn.pack(pady=30)
            return
        
        # Main content frame
        main_content = tk.Frame(self.main_frame, bg='#f0f8ff')
        main_content.pack(fill='both', expand=True, padx=30, pady=10)
        
        # Left side - Trip selection
        left_side = tk.Frame(main_content, bg='#f0f8ff')
        left_side.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        # Selection frame with better styling
        select_frame = tk.LabelFrame(left_side, text="📋 Select Trip to Complete", 
                                    font=('Arial', 14, 'bold'),
                                    bg='white', fg='#2c3e50',
                                    padx=20, pady=20)
        select_frame.pack(fill='both', expand=True)
        
        # Scrollable frame for trips
        canvas = tk.Canvas(select_frame, bg='white', highlightthickness=0)
        scrollbar = ttk.Scrollbar(select_frame, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Trip selection
        self.complete_trip_var = tk.StringVar()
        
        for i, trip in enumerate(completable_trips):
            # Create a frame for each trip option
            trip_frame = tk.Frame(scrollable_frame, bg='white', relief='ridge', bd=1)
            trip_frame.pack(fill='x', pady=8, padx=5)
            
            trip_text = f"Trip #{trip[0]} | Customer: {trip[6]}\n📍 {trip[1]} → {trip[2]}\n📅 {trip[3]} at {trip[4]}"
            
            rb = tk.Radiobutton(trip_frame, text=trip_text, 
                               variable=self.complete_trip_var, 
                               value=str(trip[0]),
                               font=('Arial', 11),
                               bg='white', fg='#34495e',
                               wraplength=500,
                               justify='left',
                               anchor='w')
            rb.pack(anchor='w', padx=10, pady=10)
        
        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')
        
        # Right side - Checklist and instructions
        right_side = tk.Frame(main_content, bg='#f0f8ff')
        right_side.pack(side='right', fill='y', padx=(10, 0))
        
        # Completion checklist frame
        checklist_frame = tk.LabelFrame(right_side, text="✅ Completion Checklist", 
                                       font=('Arial', 14, 'bold'),
                                       bg='white', fg='#2c3e50',
                                       padx=20, pady=20)
        checklist_frame.pack(fill='x', pady=(0, 15))
        
        checklist_items = [
            "✓ Customer picked up from pickup location",
            "✓ Customer safely dropped off at destination",
            "✓ Trip completed successfully",
            "✓ Payment collected (if applicable)",
            "✓ Vehicle in good condition after trip"
        ]
        
        for item in checklist_items:
            check_label = tk.Label(checklist_frame, text=item, 
                                 font=('Arial', 11),
                                 bg='white', fg='#27ae60',
                                 anchor='w')
            check_label.pack(anchor='w', pady=5, padx=10)
        
        # Important notice
        notice_frame = tk.Frame(right_side, bg='#fff3cd', relief='ridge', bd=2)
        notice_frame.pack(fill='x', pady=15)
        
        notice_text = """
⚠️  IMPORTANT:
Only mark trips as complete
after successful drop-off!

This action cannot be undone.
        """
        
        tk.Label(notice_frame, text=notice_text, 
                font=('Arial', 10, 'bold'),
                bg='#fff3cd', fg='#856404',
                justify='left').pack(pady=15, padx=15)
        
        # Action buttons frame
        btn_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        btn_frame.pack(pady=20, fill='x')
        
        # Complete button (prominent)
        complete_btn = tk.Button(btn_frame, text="✅ MARK TRIP AS COMPLETED", 
                                command=self.complete_selected_trip,
                                font=('Arial', 14, 'bold'),
                                bg='#27ae60', fg='white',
                                padx=30, pady=15,
                                relief='raised', bd=3,
                                cursor='hand2')
        complete_btn.pack(side='left', padx=10)
        
        # Back button
        back_btn = ttk.Button(btn_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_driver_dashboard, style='Custom.TButton')
        back_btn.pack(side='left', padx=10)
    
    def complete_selected_trip(self):
        """Handle trip completion with full confirmation dialog"""
        trip_id = self.complete_trip_var.get()
        if not trip_id:
            messagebox.showerror("Error", "Please select a trip to complete!")
            return
        
        # Get trip details for confirmation
        trips = self.db.get_driver_trips(self.current_user['id'])
        selected_trip = None
        for trip in trips:
            if str(trip[0]) == trip_id:
                selected_trip = trip
                break
        
        if not selected_trip:
            messagebox.showerror("Error", "Selected trip not found!")
            return
        
        # Enhanced confirmation dialog with trip details
        confirmation_message = f"""
CONFIRM TRIP COMPLETION

Trip Details:
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Trip ID: #{trip_id}
Customer: {selected_trip[6]}
Route: {selected_trip[1]} → {selected_trip[2]}
Date & Time: {selected_trip[3]} at {selected_trip[4]}
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

⚠️  IMPORTANT REMINDERS:
• Customer has been safely dropped off
• Trip was completed successfully
• Payment collected (if applicable)
• This action CANNOT be undone

Are you sure you want to mark this trip as COMPLETED?
        """
        
        # Full confirmation dialog
        result = messagebox.askyesno("✅ Confirm Trip Completion", confirmation_message)
        if not result:
            return
        
        # Update trip status to completed
        success = self.complete_trip(int(trip_id))
        
        if success:
            success_message = f"""
✅ TRIP COMPLETED SUCCESSFULLY!

Trip #{trip_id} has been marked as completed.

Thank you for providing excellent service! 🎉

The customer will see the updated status.
            """
            messagebox.showinfo("Success", success_message)
            self.show_driver_dashboard()
        else:
            messagebox.showerror("Error", 
                                "Failed to complete trip.\n\n" +
                                "Possible reasons:\n" +
                                "• Trip may have already been completed\n" +
                                "• Trip may have been cancelled\n" +
                                "• Please contact admin if issue persists")
    
    def complete_trip(self, trip_id):
        """Update trip status to completed in database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Verify the trip belongs to this driver and is assigned
            cursor.execute('''
                SELECT id FROM bookings 
                WHERE id = ? AND driver_id = ? AND status = 'assigned'
            ''', (trip_id, self.current_user['id']))
            
            if not cursor.fetchone():
                conn.close()
                return False
            
            # Update status to completed
            cursor.execute('''
                UPDATE bookings SET status = 'completed' WHERE id = ?
            ''', (trip_id,))
            
            conn.commit()
            success = cursor.rowcount > 0
            conn.close()
            return success
            
        except Exception as e:
            conn.close()
            return False
    
    def show_update_trip(self):
        """Display update trip interface for drivers"""
        self.main_app.clear_frame()
        
        # Title
        title_label = ttk.Label(self.main_frame, text="🔄 Update Trip Details", 
                               style='Title.TLabel')
        title_label.pack(pady=30)
        
        # Get assigned trips that can be updated
        trips = self.db.get_driver_trips(self.current_user['id'])
        updatable_trips = [t for t in trips if t[5] in ['assigned']]
        
        if not updatable_trips:
            no_trips_label = tk.Label(self.main_frame, text="No trips to update! 🚗\nOnly assigned trips can be updated.", 
                                     font=('Arial', 16),
                                     bg='#f0f8ff', fg='#7f8c8d')
            no_trips_label.pack(pady=50)
            
            back_btn = ttk.Button(self.main_frame, text="⬅️ Back to Dashboard", 
                                 command=self.show_driver_dashboard, style='Custom.TButton')
            back_btn.pack(pady=20)
            return
        
        # Selection frame
        select_frame = tk.LabelFrame(self.main_frame, text="Select Trip to Update", 
                                    font=('Arial', 14, 'bold'),
                                    bg='white', fg='#2c3e50',
                                    padx=20, pady=20)
        select_frame.pack(pady=20)
        
        # Trip selection
        self.selected_trip_var = tk.StringVar()
        
        for trip in updatable_trips:
            trip_text = f"Trip ID: {trip[0]} | Customer: {trip[6]} | {trip[1]} → {trip[2]} | {trip[3]} {trip[4]}"
            rb = tk.Radiobutton(select_frame, text=trip_text, 
                               variable=self.selected_trip_var, 
                               value=str(trip[0]),
                               font=('Arial', 11),
                               bg='white', fg='#34495e',
                               wraplength=600)
            rb.pack(anchor='w', pady=5)
        
        # Update form (initially hidden)
        self.update_form_frame = tk.LabelFrame(self.main_frame, text="Update Trip Details", 
                                              font=('Arial', 14, 'bold'),
                                              bg='white', fg='#2c3e50',
                                              padx=30, pady=20)
        
        # Form fields
        tk.Label(self.update_form_frame, text="Pickup Location:", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=0, column=0, sticky='e', padx=10, pady=10)
        self.update_pickup_entry = tk.Entry(self.update_form_frame, font=('Arial', 12), width=30)
        self.update_pickup_entry.grid(row=0, column=1, padx=10, pady=10)
        
        tk.Label(self.update_form_frame, text="Drop-off Location:", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=1, column=0, sticky='e', padx=10, pady=10)
        self.update_dropoff_entry = tk.Entry(self.update_form_frame, font=('Arial', 12), width=30)
        self.update_dropoff_entry.grid(row=1, column=1, padx=10, pady=10)
        
        tk.Label(self.update_form_frame, text="Date (YYYY-MM-DD):", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=2, column=0, sticky='e', padx=10, pady=10)
        self.update_date_entry = tk.Entry(self.update_form_frame, font=('Arial', 12), width=30)
        self.update_date_entry.grid(row=2, column=1, padx=10, pady=10)
        
        tk.Label(self.update_form_frame, text="Time (HH:MM):", font=('Arial', 12, 'bold'),
                bg='white', fg='#34495e').grid(row=3, column=0, sticky='e', padx=10, pady=10)
        self.update_time_entry = tk.Entry(self.update_form_frame, font=('Arial', 12), width=30)
        self.update_time_entry.grid(row=3, column=1, padx=10, pady=10)
        
        # Instructions frame
        instructions_frame = tk.Frame(self.main_frame, bg='#e8f4fd', relief='ridge', bd=2)
        instructions_frame.pack(pady=20, padx=50, fill='x')
        
        instructions_text = """
📋 TRIP UPDATE GUIDELINES:
• Only update trip details if requested by customer
• Confirm changes with customer before updating
• Ensure new pickup/dropoff locations are accessible
• Update time only if customer agrees to the change
• Contact customer after making updates to confirm
        """
        
        tk.Label(instructions_frame, text=instructions_text, 
                font=('Arial', 10),
                bg='#e8f4fd', fg='#2c3e50',
                justify='left').pack(pady=10)
        
        # Buttons
        btn_frame = tk.Frame(self.main_frame, bg='#f0f8ff')
        btn_frame.pack(pady=20)
        
        show_form_btn = ttk.Button(btn_frame, text="📝 Load Selected Trip", 
                                  command=self.load_trip_for_update, style='Custom.TButton')
        show_form_btn.pack(side='left', padx=10)
        
        update_btn = ttk.Button(btn_frame, text="✅ Update Trip", 
                               command=self.update_trip, style='Custom.TButton')
        update_btn.pack(side='left', padx=10)
        
        back_btn = ttk.Button(btn_frame, text="⬅️ Back to Dashboard", 
                             command=self.show_driver_dashboard, style='Custom.TButton')
        back_btn.pack(side='left', padx=10)
    
    def load_trip_for_update(self):
        """Load selected trip details into update form"""
        trip_id = self.selected_trip_var.get()
        if not trip_id:
            messagebox.showerror("Error", "Please select a trip to update!")
            return
        
        # Find the selected trip
        trips = self.db.get_driver_trips(self.current_user['id'])
        selected_trip = None
        for trip in trips:
            if str(trip[0]) == trip_id:
                selected_trip = trip
                break
        
        if selected_trip:
            # Populate form fields
            self.update_pickup_entry.delete(0, 'end')
            self.update_pickup_entry.insert(0, selected_trip[1])
            
            self.update_dropoff_entry.delete(0, 'end')
            self.update_dropoff_entry.insert(0, selected_trip[2])
            
            self.update_date_entry.delete(0, 'end')
            self.update_date_entry.insert(0, selected_trip[3])
            
            self.update_time_entry.delete(0, 'end')
            self.update_time_entry.insert(0, selected_trip[4])
            
            # Show the form
            self.update_form_frame.pack(pady=20)
    
    def update_trip(self):
        """Handle trip update by driver"""
        from datetime import datetime
        
        trip_id = self.selected_trip_var.get()
        if not trip_id:
            messagebox.showerror("Error", "Please select a trip to update!")
            return
        
        pickup = self.update_pickup_entry.get().strip()
        dropoff = self.update_dropoff_entry.get().strip()
        trip_date = self.update_date_entry.get().strip()
        trip_time = self.update_time_entry.get().strip()
        
        # Validation
        if not all([pickup, dropoff, trip_date, trip_time]):
            messagebox.showerror("Error", "Please fill in all fields!")
            return
        
        # Date and time validation
        try:
            datetime.strptime(trip_date, '%Y-%m-%d')
            datetime.strptime(trip_time, '%H:%M')
        except ValueError:
            messagebox.showerror("Error", "Please enter valid date (YYYY-MM-DD) and time (HH:MM)!")
            return
        
        # Check if trip is in the future
        trip_datetime = datetime.strptime(f"{trip_date} {trip_time}", '%Y-%m-%d %H:%M')
        if trip_datetime <= datetime.now():
            messagebox.showerror("Error", "Trip time must be in the future!")
            return
        
        # Confirm update
        result = messagebox.askyesno("Confirm Trip Update", 
                                    "Are you sure you want to update this trip?\n\n" +
                                    "⚠️ Make sure you have confirmed these changes with the customer!")
        if not result:
            return
        
        # Update trip
        success = self.update_trip_details(int(trip_id), pickup, dropoff, trip_date, trip_time)
        
        if success:
            messagebox.showinfo("Success", "Trip updated successfully! 🎉\n\nPlease contact the customer to confirm the changes.")
            self.show_driver_dashboard()
        else:
            messagebox.showerror("Error", "Failed to update trip. Please try again.")
    
    def update_trip_details(self, trip_id, pickup, dropoff, trip_date, trip_time):
        """Update trip details in database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        try:
            # Verify the trip belongs to this driver and is assigned
            cursor.execute('''
                SELECT id FROM bookings 
                WHERE id = ? AND driver_id = ? AND status = 'assigned'
            ''', (trip_id, self.current_user['id']))
            
            if not cursor.fetchone():
                conn.close()
                return False
            
            # Update trip details
            cursor.execute('''
                UPDATE bookings 
                SET pickup_location = ?, dropoff_location = ?, booking_date = ?, booking_time = ?
                WHERE id = ?
            ''', (pickup, dropoff, trip_date, trip_time, trip_id))
            
            conn.commit()
            success = cursor.rowcount > 0
            conn.close()
            return success
            
        except Exception as e:
            conn.close()
            return False
