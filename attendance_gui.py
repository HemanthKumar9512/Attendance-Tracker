"""
Main GUI Application for Attendance System - ERROR FREE VERSION
Phase 3 with Face Recognition, Charts, Email
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import datetime
import os
import csv
from database import AttendanceDatabase

# ========== GLOBAL VARIABLE ==========
FACE_RECOGNITION_AVAILABLE = True  # Set to True - MANDATORY

class AttendanceSystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Attendance System v3.0")
        self.root.geometry("1200x700")
        self.root.minsize(1000, 600)
        
        # Initialize database
        self.db = AttendanceDatabase()
        
        # Initialize face system
        self.face_system = None
        try:
            from face_system import FaceSystem
            self.face_system = FaceSystem()
            print("✅ Face system initialized successfully")
        except ImportError as e:
            print(f"❌ Face system import error: {e}")
            messagebox.showerror("Facial Recognition Required", 
                               "Face recognition is MANDATORY!\n\n"
                               "Install missing modules:\n"
                               "pip install opencv-python\n"
                               "pip install face-recognition")
            self.root.destroy()
            return
        except Exception as e:
            print(f"❌ Face system init error: {e}")
            messagebox.showerror("Facial Recognition Error", 
                               f"Face system failed to initialize:\n{e}")
            self.root.destroy()
            return
        
        # Configure styles
        self.configure_styles()
        
        # Create main interface
        self.create_widgets()
        
        # Load initial data
        self.load_initial_data()
        
        # Bind close event
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def configure_styles(self):
        """Configure ttk styles"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure colors
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#34495e',
            'accent': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c',
            'light': '#ecf0f1',
            'dark': '#2c3e50'
        }
        
        # Configure styles
        self.style.configure('Title.TLabel', 
                           font=('Arial', 24, 'bold'),
                           foreground=self.colors['primary'])
        self.style.configure('Header.TLabel',
                           font=('Arial', 14, 'bold'),
                           foreground=self.colors['secondary'])
        self.style.configure('Card.TFrame',
                           background='white',
                           relief='raised',
                           borderwidth=1)
    
    def create_widgets(self):
        """Create all GUI widgets"""
        # Create main container
        main_container = ttk.Frame(self.root)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header
        self.create_header(main_container)
        
        # Content area with tabs
        self.create_tabbed_interface(main_container)
        
        # Status bar
        self.create_status_bar(main_container)
    
    def create_header(self, parent):
        """Create application header"""
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill=tk.X, pady=(0, 20))
        
        # Title
        title_label = ttk.Label(
            header_frame,
            text="📊 Smart Attendance System v3.0",
            style='Title.TLabel'
        )
        title_label.pack(side=tk.LEFT)
        
        # Date and time
        self.date_time_label = ttk.Label(
            header_frame,
            text=self.get_current_datetime(),
            font=('Arial', 10)
        )
        self.date_time_label.pack(side=tk.RIGHT)
        
        # Update date/time every second
        self.update_datetime()
    
    def create_tabbed_interface(self, parent):
        """Create tabbed interface for different sections"""
        # Create notebook (tabs)
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Create tabs
        self.create_dashboard_tab()
        self.create_registration_tab()
        self.create_attendance_tab()
        self.create_students_tab()
        self.create_reports_tab()
        self.create_charts_tab()
        self.create_face_recognition_tab()  # MANDATORY TAB
        self.create_settings_tab()
    
    def create_dashboard_tab(self):
        """Create dashboard tab with statistics"""
        self.dashboard_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.dashboard_tab, text="🏠 Dashboard")
        
        # Statistics cards
        stats_frame = ttk.Frame(self.dashboard_tab)
        stats_frame.pack(fill=tk.X, padx=20, pady=20)
        
        # Create statistics cards
        self.stat_cards = {}
        stats_data = [
            ("Total Students", "0", self.colors['primary']),
            ("Present Today", "0", self.colors['success']),
            ("Absent Today", "0", self.colors['danger']),
            ("Attendance Rate", "0%", self.colors['accent'])
        ]
        
        for i, (title, value, color) in enumerate(stats_data):
            card = self.create_stat_card(stats_frame, title, value, color)
            card.grid(row=0, column=i, padx=10, pady=10, sticky='nsew')
            self.stat_cards[title] = card
        
        # Configure grid
        for i in range(4):
            stats_frame.columnconfigure(i, weight=1)
        
        # Recent activity
        activity_frame = ttk.LabelFrame(self.dashboard_tab, text="Recent Activity", padding=10)
        activity_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Activity list
        self.activity_list = tk.Listbox(
            activity_frame,
            font=('Arial', 10),
            height=10
        )
        self.activity_list.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(activity_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.activity_list.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.activity_list.yview)
        
        # Quick actions
        actions_frame = ttk.Frame(self.dashboard_tab)
        actions_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        actions = [
            ("📝 Mark Attendance", self.mark_attendance_quick),
            ("👤 Add Student", self.add_student_quick),
            ("📊 View Report", self.view_report_quick),
            ("🔄 Refresh", self.refresh_dashboard)
        ]
        
        for text, command in actions:
            btn = ttk.Button(actions_frame, text=text, command=command)
            btn.pack(side=tk.LEFT, padx=5)
    
    def create_stat_card(self, parent, title, value, color):
        """Create a statistics card"""
        card = ttk.Frame(parent, style='Card.TFrame', padding=20)
        
        # Title
        title_label = ttk.Label(
            card,
            text=title,
            font=('Arial', 12, 'bold'),
            foreground=color
        )
        title_label.pack()
        
        # Value
        value_label = ttk.Label(
            card,
            text=value,
            font=('Arial', 24, 'bold'),
            foreground=color
        )
        value_label.pack(pady=(5, 0))
        
        return card
    
    def create_registration_tab(self):
        """Create student registration tab"""
        self.registration_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.registration_tab, text="👤 Registration")
        
        # Main frame
        main_frame = ttk.Frame(self.registration_tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Registration form
        form_frame = ttk.LabelFrame(main_frame, text="Student Information", padding=15)
        form_frame.pack(fill=tk.BOTH, expand=True, side=tk.LEFT, padx=(0, 10))
        
        # Form fields
        self.create_registration_form(form_frame)
        
        # Recent registrations
        recent_frame = ttk.LabelFrame(main_frame, text="Recent Registrations", padding=10)
        recent_frame.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT)
        
        # Treeview for recent students
        columns = ('ID', 'Name', 'Course', 'Department', 'Date')
        self.recent_students_tree = ttk.Treeview(
            recent_frame,
            columns=columns,
            show='headings',
            height=15
        )
        
        # Configure columns
        for col in columns:
            self.recent_students_tree.heading(col, text=col)
            self.recent_students_tree.column(col, width=100)
        
        # Scrollbar
        tree_scroll = ttk.Scrollbar(recent_frame, orient=tk.VERTICAL)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.recent_students_tree.config(yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=self.recent_students_tree.yview)
        
        # Pack treeview
        self.recent_students_tree.pack(fill=tk.BOTH, expand=True)
    
    def create_registration_form(self, parent):
        """Create registration form fields"""
        # Form variables
        self.reg_vars = {
            'name': tk.StringVar(),
            'student_id': tk.StringVar(),
            'email': tk.StringVar(),
            'phone': tk.StringVar(),
            'course': tk.StringVar(),
            'year': tk.StringVar(),
            'department': tk.StringVar()
        }
        
        # Create form grid
        row = 0
        fields = [
            ("Full Name:", 'name', True),
            ("Student ID:", 'student_id', True),
            ("Email:", 'email', False),
            ("Phone:", 'phone', False),
            ("Course:", 'course', False),
            ("Year:", 'year', False),
            ("Department:", 'department', False)
        ]
        
        for label_text, var_name, required in fields:
            # Label
            label = ttk.Label(
                parent,
                text=label_text,
                font=('Arial', 10, 'bold' if required else 'normal')
            )
            label.grid(row=row, column=0, sticky=tk.W, pady=5, padx=5)
            
            # Entry field
            entry = ttk.Entry(
                parent,
                textvariable=self.reg_vars[var_name],
                width=30,
                font=('Arial', 10)
            )
            entry.grid(row=row, column=1, pady=5, padx=5, sticky=tk.W)
            
            row += 1
        
        # Buttons
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        register_btn = ttk.Button(
            button_frame,
            text="Register Student",
            command=self.register_student,
            width=15
        )
        register_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = ttk.Button(
            button_frame,
            text="Clear Form",
            command=self.clear_registration_form,
            width=15
        )
        clear_btn.pack(side=tk.LEFT, padx=5)
    
    def create_attendance_tab(self):
        """Create attendance marking tab"""
        self.attendance_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.attendance_tab, text="📝 Attendance")
        
        # Main frame
        main_frame = ttk.Frame(self.attendance_tab)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Left panel - Manual entry
        left_frame = ttk.LabelFrame(main_frame, text="Manual Attendance", padding=15)
        left_frame.pack(fill=tk.BOTH, expand=True, side=tk.LEFT, padx=(0, 10))
        
        # Manual entry form
        self.create_manual_entry_form(left_frame)
        
        # Right panel - Today's attendance
        right_frame = ttk.LabelFrame(main_frame, text="Today's Attendance", padding=10)
        right_frame.pack(fill=tk.BOTH, expand=True, side=tk.RIGHT)
        
        # Treeview for today's attendance
        columns = ('Time', 'Student ID', 'Name', 'Status', 'Method', 'Course')
        self.today_attendance_tree = ttk.Treeview(
            right_frame,
            columns=columns,
            show='headings',
            height=15
        )
        
        # Configure columns
        col_widths = {'Time': 80, 'Student ID': 100, 'Name': 150, 
                     'Status': 80, 'Method': 100, 'Course': 120}
        for col in columns:
            self.today_attendance_tree.heading(col, text=col)
            self.today_attendance_tree.column(col, width=col_widths.get(col, 100))
        
        # Scrollbar
        tree_scroll = ttk.Scrollbar(right_frame, orient=tk.VERTICAL)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.today_attendance_tree.config(yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=self.today_attendance_tree.yview)
        
        # Pack treeview
        self.today_attendance_tree.pack(fill=tk.BOTH, expand=True)
        
        # Action buttons below treeview
        action_frame = ttk.Frame(right_frame)
        action_frame.pack(fill=tk.X, pady=(10, 0))
        
        export_btn = ttk.Button(
            action_frame,
            text="Export Today",
            command=self.export_today_attendance,
            width=12
        )
        export_btn.pack(side=tk.LEFT, padx=5)
        
        clear_btn = ttk.Button(
            action_frame,
            text="Clear All",
            command=self.clear_today_attendance,
            width=12
        )
        clear_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_btn = ttk.Button(
            action_frame,
            text="Refresh",
            command=self.load_today_attendance,
            width=12
        )
        refresh_btn.pack(side=tk.LEFT, padx=5)
    
    def create_manual_entry_form(self, parent):
        """Create manual attendance entry form"""
        # Student selection
        ttk.Label(
            parent,
            text="Student ID:",
            font=('Arial', 10, 'bold')
        ).grid(row=0, column=0, sticky=tk.W, pady=10, padx=5)
        
        self.attendance_student_var = tk.StringVar()
        self.student_combo = ttk.Combobox(
            parent,
            textvariable=self.attendance_student_var,
            width=25,
            font=('Arial', 10)
        )
        self.student_combo.grid(row=0, column=1, pady=10, padx=5, sticky=tk.W)
        
        # Status selection
        ttk.Label(
            parent,
            text="Status:",
            font=('Arial', 10, 'bold')
        ).grid(row=1, column=0, sticky=tk.W, pady=10, padx=5)
        
        self.status_var = tk.StringVar(value="Present")
        status_combo = ttk.Combobox(
            parent,
            textvariable=self.status_var,
            values=["Present", "Absent", "Late"],
            width=15,
            state='readonly',
            font=('Arial', 10)
        )
        status_combo.grid(row=1, column=1, pady=10, padx=5, sticky=tk.W)
        
        # Late minutes (only show if status is Late)
        self.late_minutes_label = ttk.Label(
            parent,
            text="Late Minutes:",
            font=('Arial', 10)
        )
        self.late_minutes_label.grid(row=2, column=0, sticky=tk.W, pady=10, padx=5)
        
        self.late_minutes_var = tk.StringVar(value="0")
        self.late_minutes_entry = ttk.Entry(
            parent,
            textvariable=self.late_minutes_var,
            width=10,
            font=('Arial', 10)
        )
        self.late_minutes_entry.grid(row=2, column=1, pady=10, padx=5, sticky=tk.W)
        
        # Hide late minutes initially
        self.late_minutes_label.grid_remove()
        self.late_minutes_entry.grid_remove()
        
        # Bind status change
        status_combo.bind('<<ComboboxSelected>>', self.on_status_changed)
        
        # Notes
        ttk.Label(
            parent,
            text="Notes (Optional):",
            font=('Arial', 10)
        ).grid(row=3, column=0, sticky=tk.W, pady=10, padx=5)
        
        self.notes_text = tk.Text(parent, height=4, width=30, font=('Arial', 10))
        self.notes_text.grid(row=3, column=1, pady=10, padx=5, sticky=tk.W)
        
        # Mark button
        mark_btn = ttk.Button(
            parent,
            text="Mark Attendance",
            command=self.mark_manual_attendance,
            width=15
        )
        mark_btn.grid(row=4, column=0, columnspan=2, pady=20)
        
        # Email button
        email_btn = ttk.Button(
            parent,
            text="📧 Email Student",
            command=self.email_student_attendance,
            width=15
        )
        email_btn.grid(row=5, column=0, columnspan=2, pady=10)
    
    def create_students_tab(self):
        """Create students management tab"""
        self.students_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.students_tab, text="👥 Students")
        
        # Search frame
        search_frame = ttk.Frame(self.students_tab)
        search_frame.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        ttk.Label(
            search_frame,
            text="Search:",
            font=('Arial', 10, 'bold')
        ).pack(side=tk.LEFT, padx=5)
        
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=30,
            font=('Arial', 10)
        )
        search_entry.pack(side=tk.LEFT, padx=5)
        
        search_btn = ttk.Button(
            search_frame,
            text="Search",
            command=self.search_students,
            width=10
        )
        search_btn.pack(side=tk.LEFT, padx=5)
        
        refresh_btn = ttk.Button(
            search_frame,
            text="Refresh",
            command=self.load_all_students,
            width=10
        )
        refresh_btn.pack(side=tk.LEFT, padx=5)
        
        # Students list frame
        list_frame = ttk.LabelFrame(self.students_tab, text="All Students", padding=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        # Treeview for all students
        columns = ('Student ID', 'Name', 'Email', 'Phone', 'Course', 'Department', 'Year')
        self.all_students_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show='headings',
            height=15
        )
        
        # Configure columns
        col_widths = {
            'Student ID': 100, 'Name': 150, 'Email': 150,
            'Phone': 100, 'Course': 120, 'Department': 120, 'Year': 50
        }
        for col in columns:
            self.all_students_tree.heading(col, text=col)
            self.all_students_tree.column(col, width=col_widths.get(col, 100))
        
        # Scrollbar
        tree_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.all_students_tree.config(yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=self.all_students_tree.yview)
        
        # Pack treeview
        self.all_students_tree.pack(fill=tk.BOTH, expand=True)
        
        # Action buttons
        action_frame = ttk.Frame(self.students_tab)
        action_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        buttons = [
            ("Edit Student", self.edit_student),
            ("Delete Student", self.delete_student),
            ("View Attendance", self.view_student_attendance),
            ("Export Students", self.export_students)
        ]
        
        for text, command in buttons:
            btn = ttk.Button(action_frame, text=text, command=command, width=15)
            btn.pack(side=tk.LEFT, padx=5)
    
    def create_reports_tab(self):
        """Create reports tab"""
        self.reports_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.reports_tab, text="📊 Reports")
        
        # Date selection frame
        date_frame = ttk.Frame(self.reports_tab)
        date_frame.pack(fill=tk.X, padx=20, pady=20)
        
        ttk.Label(
            date_frame,
            text="Select Date:",
            font=('Arial', 10, 'bold')
        ).pack(side=tk.LEFT, padx=5)
        
        self.report_date_var = tk.StringVar(value=datetime.date.today().isoformat())
        date_entry = ttk.Entry(
            date_frame,
            textvariable=self.report_date_var,
            width=12,
            font=('Arial', 10)
        )
        date_entry.pack(side=tk.LEFT, padx=5)
        
        generate_btn = ttk.Button(
            date_frame,
            text="Generate Report",
            command=self.generate_report,
            width=15
        )
        generate_btn.pack(side=tk.LEFT, padx=5)
        
        # Report type
        ttk.Label(
            date_frame,
            text="Report Type:",
            font=('Arial', 10)
        ).pack(side=tk.LEFT, padx=(20, 5))
        
        self.report_type_var = tk.StringVar(value="Daily")
        report_type_combo = ttk.Combobox(
            date_frame,
            textvariable=self.report_type_var,
            values=["Daily", "Monthly", "Student"],
            width=10,
            state='readonly',
            font=('Arial', 10)
        )
        report_type_combo.pack(side=tk.LEFT, padx=5)
        
        # Report display frame
        report_frame = ttk.LabelFrame(self.reports_tab, text="Attendance Report", padding=10)
        report_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))
        
        # Treeview for report
        columns = ('Date', 'Student ID', 'Name', 'Status', 'Time', 'Method', 'Course')
        self.report_tree = ttk.Treeview(
            report_frame,
            columns=columns,
            show='headings',
            height=10
        )
        
        # Configure columns
        col_widths = {
            'Date': 100, 'Student ID': 100, 'Name': 150,
            'Status': 80, 'Time': 80, 'Method': 100, 'Course': 120
        }
        for col in columns:
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=col_widths.get(col, 100))
        
        # Scrollbar
        tree_scroll = ttk.Scrollbar(report_frame, orient=tk.VERTICAL)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.report_tree.config(yscrollcommand=tree_scroll.set)
        tree_scroll.config(command=self.report_tree.yview)
        
        # Pack treeview
        self.report_tree.pack(fill=tk.BOTH, expand=True)
        
        # Statistics frame
        stats_frame = ttk.LabelFrame(self.reports_tab, text="Statistics", padding=10)
        stats_frame.pack(fill=tk.X, padx=20, pady=(0, 10))
        
        self.stats_text = tk.Text(stats_frame, height=6, width=80, font=('Arial', 10))
        self.stats_text.pack(fill=tk.X)
        
        # Export buttons
        export_frame = ttk.Frame(self.reports_tab)
        export_frame.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        export_csv_btn = ttk.Button(
            export_frame,
            text="Export to CSV",
            command=self.export_report_csv,
            width=15
        )
        export_csv_btn.pack(side=tk.LEFT, padx=5)
        
        export_pdf_btn = ttk.Button(
            export_frame,
            text="Export to PDF",
            command=self.export_report_pdf,
            width=15
        )
        export_pdf_btn.pack(side=tk.LEFT, padx=5)
    
    def create_charts_tab(self):
        """Create charts tab"""
        self.charts_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.charts_tab, text="📈 Charts")
        
        # Main frame
        main_frame = ttk.Frame(self.charts_tab, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = ttk.Label(
            main_frame,
            text="Attendance Charts",
            font=('Arial', 18, 'bold')
        )
        title.pack(pady=10)
        
        # Buttons frame
        buttons_frame = ttk.Frame(main_frame)
        buttons_frame.pack(pady=10)
        
        # Chart buttons
        chart_types = [
            ("📊 Daily Attendance", self.show_daily_chart),
        ]
        
        for text, command in chart_types:
            btn = ttk.Button(buttons_frame, text=text, command=command, width=20)
            btn.pack(side=tk.LEFT, padx=5)
        
        # Chart display area
        self.chart_frame = ttk.Frame(main_frame)
        self.chart_frame.pack(fill=tk.BOTH, expand=True, pady=10)
    
    def create_face_recognition_tab(self):
        """Create face recognition tab (MANDATORY)"""
        self.face_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.face_tab, text="📷 Face Recognition")
        
        # Main frame
        main_frame = ttk.Frame(self.face_tab, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = ttk.Label(
            main_frame,
            text="Face Recognition System (Mandatory)",
            font=('Arial', 18, 'bold')
        )
        title.pack(pady=10)
        
        # ======== SECTION 1: REGISTER FACE ========
        reg_frame = ttk.LabelFrame(main_frame, text="1. Register New Face", padding=15)
        reg_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(reg_frame, text="Student ID:").grid(row=0, column=0, padx=5, pady=5)
        
        self.face_student_id = tk.StringVar()
        ttk.Entry(reg_frame, textvariable=self.face_student_id, width=20).grid(row=0, column=1, padx=5, pady=5)
        
        register_btn = ttk.Button(
            reg_frame,
            text="📸 Take Photo & Register Face",
            command=self.register_face,
            width=25
        )
        register_btn.grid(row=0, column=2, padx=20)
        
        # ======== SECTION 2: SCAN FACES ========
        scan_frame = ttk.LabelFrame(main_frame, text="2. Scan for Attendance", padding=15)
        scan_frame.pack(fill=tk.X, pady=10)
        
        scan_btn = ttk.Button(
            scan_frame,
            text="👁️ Start Face Scanner",
            command=self.start_face_scan,
            width=25
        )
        scan_btn.pack(side=tk.LEFT, padx=5)
        
        auto_mark_btn = ttk.Button(
            scan_frame,
            text="✅ Auto-Mark Recognized",
            command=self.auto_mark_attendance,
            width=25
        )
        auto_mark_btn.pack(side=tk.LEFT, padx=5)
        
        # ======== SECTION 3: STATUS ========
        status_frame = ttk.LabelFrame(main_frame, text="Status", padding=15)
        status_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.face_status = tk.Text(status_frame, height=10, width=60, font=('Arial', 10))
        self.face_status.pack(fill=tk.BOTH, expand=True)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(self.face_status)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.face_status.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.face_status.yview)
    
    def create_settings_tab(self):
        """Create settings tab"""
        self.settings_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_tab, text="⚙️ Settings")
        
        # Settings frame
        settings_frame = ttk.Frame(self.settings_tab, padding=20)
        settings_frame.pack(fill=tk.BOTH, expand=True)
        
        # Database settings
        db_frame = ttk.LabelFrame(settings_frame, text="Database", padding=10)
        db_frame.pack(fill=tk.X, pady=(0, 10))
        
        backup_btn = ttk.Button(
            db_frame,
            text="Backup Database",
            command=self.backup_database,
            width=15
        )
        backup_btn.pack(side=tk.LEFT, padx=5)
        
        restore_btn = ttk.Button(
            db_frame,
            text="Restore Database",
            command=self.restore_database,
            width=15
        )
        restore_btn.pack(side=tk.LEFT, padx=5)
        
        cloud_btn = ttk.Button(
            db_frame,
            text="☁️ Cloud Backup",
            command=self.cloud_backup,
            width=15
        )
        cloud_btn.pack(side=tk.LEFT, padx=5)
        
        # Export settings
        export_frame = ttk.LabelFrame(settings_frame, text="Export", padding=10)
        export_frame.pack(fill=tk.X, pady=(0, 10))
        
        export_all_btn = ttk.Button(
            export_frame,
            text="Export All Data",
            command=self.export_all_data,
            width=15
        )
        export_all_btn.pack(side=tk.LEFT, padx=5)
        
        # Application settings
        app_frame = ttk.LabelFrame(settings_frame, text="Application", padding=10)
        app_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(
            app_frame,
            text="Theme:",
            font=('Arial', 10)
        ).grid(row=0, column=0, sticky=tk.W, pady=5, padx=5)
        
        self.theme_var = tk.StringVar(value="light")
        theme_combo = ttk.Combobox(
            app_frame,
            textvariable=self.theme_var,
            values=["light", "dark"],
            width=15,
            state='readonly',
            font=('Arial', 10)
        )
        theme_combo.grid(row=0, column=1, pady=5, padx=5, sticky=tk.W)
        
        # Save button
        save_btn = ttk.Button(
            settings_frame,
            text="Save Settings",
            command=self.save_settings,
            width=15
        )
        save_btn.pack(pady=10)
        
        # Status label
        self.settings_status = ttk.Label(
            settings_frame,
            text="",
            font=('Arial', 10)
        )
        self.settings_status.pack()
    
    def create_status_bar(self, parent):
        """Create status bar at bottom"""
        self.status_bar = ttk.Label(
            parent,
            text="Ready",
            relief=tk.SUNKEN,
            anchor=tk.W,
            font=('Arial', 9)
        )
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM, pady=(5, 0))
    
    # ========== Database Operations ==========
    
    def load_initial_data(self):
        """Load initial data on startup"""
        self.load_all_students()
        self.load_today_attendance()
        self.load_recent_students()
        self.update_dashboard_stats()
        
        # Update student combo in attendance tab
        self.update_student_combo()
    
    def load_all_students(self):
        """Load all students into treeview"""
        # Clear existing items
        for item in self.all_students_tree.get_children():
            self.all_students_tree.delete(item)
    
        students = self.db.get_all_students()
    
        for student in students:
            # Use .get() method to safely access dictionary values
            self.all_students_tree.insert('', tk.END, values=(
                student.get('student_id', ''),
                student.get('name', ''),
                student.get('email', ''),
                student.get('phone', ''),
                student.get('course', ''),
                student.get('department', ''),
                student.get('year', '')
            ))
    
    def load_recent_students(self):
        """Load recent students into treeview"""
        # Clear existing items
        for item in self.recent_students_tree.get_children():
            self.recent_students_tree.delete(item)
    
        students = self.db.get_all_students(limit=10)
    
        for student in students:
            # Get registration_date safely
            reg_date = student.get('registration_date', '')
            if reg_date and len(reg_date) >= 10:
                reg_date = reg_date[:10]
        
            self.recent_students_tree.insert('', tk.END, values=(
                student.get('student_id', ''),
                student.get('name', ''),
                student.get('course', ''),
                student.get('department', ''),
                reg_date  # Just date part
            ))
    
    def load_today_attendance(self):
        """Load today's attendance into treeview"""
        # Clear existing items
        for item in self.today_attendance_tree.get_children():
            self.today_attendance_tree.delete(item)
        
        attendance = self.db.get_today_attendance()
        
        for record in attendance:
            self.today_attendance_tree.insert('', tk.END, values=(
                record['time'],
                record['student_id'],
                record['name'],
                record['status'],
                record['check_type'],
                record['course']
            ))
    
    def update_student_combo(self):
        """Update student combo box with all student IDs"""
        students = self.db.get_all_students()
        student_ids = [student['student_id'] for student in students]
        self.student_combo['values'] = student_ids
        
        if student_ids:
            self.student_combo.set(student_ids[0])
    
    def update_dashboard_stats(self):
        """Update dashboard statistics"""
        summary = self.db.get_attendance_summary()
        
        # Update stat cards
        if 'Total Students' in self.stat_cards:
            total_label = self.stat_cards['Total Students'].winfo_children()[1]
            total_label.config(text=str(summary['total_students']))
        
        if 'Present Today' in self.stat_cards:
            present_label = self.stat_cards['Present Today'].winfo_children()[1]
            present_label.config(text=str(summary['present']))
        
        if 'Absent Today' in self.stat_cards:
            absent_label = self.stat_cards['Absent Today'].winfo_children()[1]
            absent_label.config(text=str(summary['absent_students']))
        
        if 'Attendance Rate' in self.stat_cards:
            rate_label = self.stat_cards['Attendance Rate'].winfo_children()[1]
            rate_label.config(text=f"{summary['attendance_rate']:.1f}%")
    
    # ========== Event Handlers ==========
    
    def register_student(self):
        """Handle student registration"""
        # Get form data
        data = {}
        for key, var in self.reg_vars.items():
            data[key] = var.get().strip()
        
        # Validate required fields
        if not data['name'] or not data['student_id']:
            messagebox.showwarning("Validation Error", "Name and Student ID are required!")
            return
        
        # Add student to database
        success, message = self.db.add_student(data)
        
        if success:
            messagebox.showinfo("Success", message)
            self.clear_registration_form()
            self.load_all_students()
            self.load_recent_students()
            self.update_student_combo()
            self.update_dashboard_stats()
            self.add_activity(f"Registered student: {data['name']} ({data['student_id']})")
        else:
            messagebox.showerror("Error", message)
    
    def clear_registration_form(self):
        """Clear registration form fields"""
        for var in self.reg_vars.values():
            var.set('')
    
    def mark_manual_attendance(self):
        """Handle manual attendance marking"""
        student_id = self.attendance_student_var.get().strip()
        status = self.status_var.get()
        late_minutes = self.late_minutes_var.get() if status == "Late" else 0
        notes = self.notes_text.get("1.0", tk.END).strip()
        
        if not student_id:
            messagebox.showwarning("Validation Error", "Please select a student!")
            return
        
        # Validate student exists
        student = self.db.get_student(student_id)
        if not student:
            messagebox.showerror("Error", f"Student ID {student_id} not found!")
            return
        
        # Mark attendance
        success, message = self.db.mark_attendance(
            student_id, status, "Manual", late_minutes, notes
        )
        
        if success:
            messagebox.showinfo("Success", message)
            self.load_today_attendance()
            self.update_dashboard_stats()
            self.add_activity(f"Marked {status} for {student['name']}")
            
            # Clear notes
            self.notes_text.delete("1.0", tk.END)
        else:
            messagebox.showerror("Error", message)
    
    def on_status_changed(self, event):
        """Handle status selection change"""
        if self.status_var.get() == "Late":
            self.late_minutes_label.grid()
            self.late_minutes_entry.grid()
        else:
            self.late_minutes_label.grid_remove()
            self.late_minutes_entry.grid_remove()
    
    def search_students(self):
        """Search students based on search term"""
        search_term = self.search_var.get().strip()
        
        if not search_term:
            self.load_all_students()
            return
        
        # Clear existing items
        for item in self.all_students_tree.get_children():
            self.all_students_tree.delete(item)
        
        students = self.db.search_students(search_term)
        
        for student in students:
            self.all_students_tree.insert('', tk.END, values=(
                student['student_id'],
                student['name'],
                student['email'],
                student['phone'],
                student['course'],
                student['department'],
                student['year']
            ))
    
    def edit_student(self):
        """Edit selected student"""
        selected = self.all_students_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student to edit!")
            return
        
        # Get selected student ID
        item = selected[0]
        student_id = self.all_students_tree.item(item, 'values')[0]
        
        # Get student data
        student = self.db.get_student(student_id)
        if not student:
            messagebox.showerror("Error", "Student not found!")
            return
        
        # Create edit dialog
        self.create_edit_dialog(student)
    
    def create_edit_dialog(self, student):
        """Create edit student dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Edit Student")
        dialog.geometry("400x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (400 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (400 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Form frame
        form_frame = ttk.Frame(dialog, padding=20)
        form_frame.pack(fill=tk.BOTH, expand=True)
        
        # Form variables
        edit_vars = {
            'name': tk.StringVar(value=student['name']),
            'email': tk.StringVar(value=student['email']),
            'phone': tk.StringVar(value=student['phone']),
            'course': tk.StringVar(value=student['course']),
            'year': tk.StringVar(value=student['year']),
            'department': tk.StringVar(value=student['department'])
        }
        
        # Create form
        row = 0
        fields = [
            ("Name:", 'name'),
            ("Email:", 'email'),
            ("Phone:", 'phone'),
            ("Course:", 'course'),
            ("Year:", 'year'),
            ("Department:", 'department')
        ]
        
        for label_text, var_name in fields:
            ttk.Label(form_frame, text=label_text).grid(row=row, column=0, sticky=tk.W, pady=5)
            ttk.Entry(form_frame, textvariable=edit_vars[var_name], width=30).grid(
                row=row, column=1, pady=5, padx=(10, 0)
            )
            row += 1
        
        # Student ID (readonly)
        ttk.Label(form_frame, text="Student ID:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Label(form_frame, text=student['student_id'], font=('Arial', 10, 'bold')).grid(
            row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0)
        )
        row += 1
        
        # Buttons
        button_frame = ttk.Frame(form_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        
        def save_changes():
            data = {key: var.get().strip() for key, var in edit_vars.items()}
            success, message = self.db.update_student(student['student_id'], data)
            
            if success:
                messagebox.showinfo("Success", message)
                self.load_all_students()
                self.load_recent_students()
                self.update_student_combo()
                dialog.destroy()
            else:
                messagebox.showerror("Error", message)
        
        ttk.Button(button_frame, text="Save", command=save_changes, width=10).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy, width=10).pack(side=tk.LEFT, padx=5)
    
    def delete_student(self):
        """Delete selected student"""
        selected = self.all_students_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student to delete!")
            return
        
        # Get selected student info
        item = selected[0]
        values = self.all_students_tree.item(item, 'values')
        student_id = values[0]
        student_name = values[1]
        
        # Confirm deletion
        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete {student_name} ({student_id})?\n\n"
            "This will also delete all attendance records for this student."
        )
        
        if confirm:
            success, message = self.db.delete_student(student_id)
            
            if success:
                messagebox.showinfo("Success", message)
                self.load_all_students()
                self.load_recent_students()
                self.load_today_attendance()
                self.update_student_combo()
                self.update_dashboard_stats()
                self.add_activity(f"Deleted student: {student_name}")
            else:
                messagebox.showerror("Error", message)
    
    def view_student_attendance(self):
        """View attendance history for selected student"""
        selected = self.all_students_tree.selection()
        if not selected:
            messagebox.showwarning("No Selection", "Please select a student!")
            return
        
        # Get selected student ID
        item = selected[0]
        student_id = self.all_students_tree.item(item, 'values')[0]
        
        # Get student data
        student = self.db.get_student(student_id)
        if not student:
            messagebox.showerror("Error", "Student not found!")
            return
        
        # Create attendance history dialog
        self.create_attendance_history_dialog(student)
    
    def create_attendance_history_dialog(self, student):
        """Create attendance history dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Attendance History - {student['name']}")
        dialog.geometry("800x500")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Center dialog
        dialog.update_idletasks()
        x = self.root.winfo_x() + (self.root.winfo_width() // 2) - (800 // 2)
        y = self.root.winfo_y() + (self.root.winfo_height() // 2) - (500 // 2)
        dialog.geometry(f"+{x}+{y}")
        
        # Header
        header_frame = ttk.Frame(dialog, padding=10)
        header_frame.pack(fill=tk.X)
        
        ttk.Label(
            header_frame,
            text=f"📊 Attendance History for {student['name']} ({student['student_id']})",
            font=('Arial', 14, 'bold')
        ).pack(side=tk.LEFT)
        
        # Get attendance history
        history = self.db.get_student_attendance_history(student['student_id'])
        
        # Statistics
        stats_frame = ttk.Frame(dialog, padding=10)
        stats_frame.pack(fill=tk.X)
        
        if history:
            total = len(history)
            present = sum(1 for h in history if h['status'] == 'Present')
            absent = sum(1 for h in history if h['status'] == 'Absent')
            late = sum(1 for h in history if h['status'] == 'Late')
            rate = ((present + late) / total * 100) if total > 0 else 0
            
            stats_text = f"Total: {total} | Present: {present} | Absent: {absent} | Late: {late} | Rate: {rate:.1f}%"
            ttk.Label(stats_frame, text=stats_text, font=('Arial', 10, 'bold')).pack()
        
        # Treeview for attendance history
        tree_frame = ttk.Frame(dialog)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        columns = ('Date', 'Time', 'Status', 'Method', 'Late Minutes', 'Notes')
        tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=tree.yview)
        
        # Pack treeview
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Load data
        for record in history:
            tree.insert('', tk.END, values=(
                record['date'],
                record['time'],
                record['status'],
                record['check_type'],
                record['late_minutes'],
                record['notes'][:50]  # First 50 characters
            ))
    
    def generate_report(self):
        """Generate attendance report"""
        date = self.report_date_var.get().strip()
        report_type = self.report_type_var.get()
        
        if not date:
            messagebox.showwarning("Validation Error", "Please select a date!")
            return
        
        # Clear existing items
        for item in self.report_tree.get_children():
            self.report_tree.delete(item)
        
        if report_type == "Daily":
            self.generate_daily_report(date)
        elif report_type == "Monthly":
            self.generate_monthly_report(date)
        elif report_type == "Student":
            self.generate_student_report()
    
    def generate_daily_report(self, date):
        """Generate daily attendance report"""
        attendance = self.db.get_attendance_by_date(date)
        summary = self.db.get_attendance_summary(date)
        
        # Load data into treeview
        for record in attendance:
            self.report_tree.insert('', tk.END, values=(
                record['date'] if 'date' in record else date,
                record['student_id'],
                record['name'],
                record['status'],
                record['time'],
                record['check_type'],
                record['course']
            ))
        
        # Update statistics
        self.update_report_stats(summary)
    
    def generate_monthly_report(self, date):
        """Generate monthly attendance report"""
        # Extract year-month from date
        try:
            year_month = date[:7]  # YYYY-MM
        except:
            messagebox.showerror("Error", "Invalid date format! Use YYYY-MM-DD")
            return
        
        summary = self.db.get_monthly_summary(year_month)
        
        # Load data into treeview
        for record in summary['daily_records']:
            self.report_tree.insert('', tk.END, values=(
                record['date'],
                'Monthly Summary',
                f"Total: {record['total']}",
                f"Present: {record['present']}",
                '',
                '',
                ''
            ))
        
        # Update statistics
        stats_text = f"""
Monthly Report for {year_month}
===============================
Total Days with Records: {summary['total_days']}
Total Attendance Records: {summary['total_attendance']}
Total Present: {summary['total_present']}
Total Late: {summary['total_late']}
Average Daily Attendance: {summary['total_attendance'] / summary['total_days']:.1f} (per day)
        """
        
        self.stats_text.delete("1.0", tk.END)
        self.stats_text.insert("1.0", stats_text)
    
    def generate_student_report(self):
        """Generate student-wise report"""
        # This would need student selection
        messagebox.showinfo("Info", "Please select a student from the Students tab and use 'View Attendance'")
    
    def update_report_stats(self, summary):
        """Update report statistics text"""
        stats_text = f"""
Attendance Report for {summary['date']}
====================================
Total Students: {summary['total_students']}
Present Today: {summary['present']}
Absent Today: {summary['absent_students']}
Late Today: {summary['late']}
Attendance Rate: {summary['attendance_rate']:.1f}%
        """
        
        self.stats_text.delete("1.0", tk.END)
        self.stats_text.insert("1.0", stats_text)
    
    # ========== Chart Functions ==========
    
    def show_daily_chart(self):
        """Show daily attendance chart"""
        try:
            import matplotlib.pyplot as plt
            from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
            
            # Get last 7 days data
            import datetime
            dates = []
            present_counts = []
            
            for i in range(7):
                date = (datetime.date.today() - datetime.timedelta(days=i))
                date_str = date.isoformat()
                
                summary = self.db.get_attendance_summary(date_str)
                dates.append(date.strftime("%a"))  # Day name
                present_counts.append(summary['present'])
            
            # Reverse to show oldest to newest
            dates.reverse()
            present_counts.reverse()
            
            # Clear previous chart
            for widget in self.chart_frame.winfo_children():
                widget.destroy()
            
            # Create simple bar chart
            fig, ax = plt.subplots(figsize=(8, 4))
            colors = ['green', 'blue', 'orange', 'red', 'purple', 'brown', 'pink']
            bars = ax.bar(dates, present_counts, color=colors)
            
            ax.set_xlabel('Day')
            ax.set_ylabel('Present Students')
            ax.set_title('Last 7 Days Attendance')
            
            # Add numbers on top of bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}', ha='center', va='bottom')
            
            # Embed in Tkinter
            canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
        except Exception as e:
            messagebox.showerror("Error", f"Cannot show chart: {e}")
            print(f"Chart error: {e}")
    
    # ========== Face Recognition Functions ==========
    
    def register_face(self):
        """Register a student's face"""
        student_id = self.face_student_id.get().strip()
        
        if not student_id:
            messagebox.showerror("Error", "Enter Student ID first!")
            return
        
        # Check if student exists
        student = self.db.get_student(student_id)
        if not student:
            messagebox.showerror("Error", f"Student {student_id} not found!")
            return
        
        # Take photo and learn face
        try:
            success = self.face_system.take_photo(student_id)
            
            if success:
                messagebox.showinfo("Success", f"Face registered for {student_id}!")
                self.add_to_face_status(f"✅ Face registered: {student_id}")
            else:
                messagebox.showerror("Error", "Failed to register face!")
        except Exception as e:
            messagebox.showerror("Camera Error", f"Cannot access camera: {e}")
    
    def start_face_scan(self):
        """Start face scanning"""
        self.add_to_face_status("Starting face scanner...")
        self.add_to_face_status("Look at the camera. Press Q to stop.")
        
        # Run in background so app doesn't freeze
        import threading
        thread = threading.Thread(target=self._run_face_scan)
        thread.daemon = True
        thread.start()
    
    def _run_face_scan(self):
        """Run face scan (in background thread)"""
        try:
            recognized = self.face_system.recognize_from_camera()
            
            # Update GUI from main thread
            self.root.after(0, self._update_scan_results, recognized)
        except Exception as e:
            self.root.after(0, lambda: self.add_to_face_status(f"❌ Error: {e}"))
    
    def _update_scan_results(self, recognized_ids):
        """Update scan results in GUI"""
        self.add_to_face_status(f"\n✅ Scan complete!")
        self.add_to_face_status(f"Recognized {len(recognized_ids)} students:")
        
        for student_id in recognized_ids:
            student = self.db.get_student(student_id)
            if student:
                self.add_to_face_status(f"  - {student['name']} ({student_id})")
        
        # Save for auto-marking
        self.last_recognized = recognized_ids
    
    def auto_mark_attendance(self):
        """Auto-mark attendance for recognized faces"""
        if not hasattr(self, 'last_recognized') or not self.last_recognized:
            messagebox.showwarning("Warning", "No students recognized yet! Scan faces first.")
            return
        
        count = 0
        for student_id in self.last_recognized:
            success, message = self.db.mark_attendance(
                student_id, "Present", "Face Recognition"
            )
            if success:
                count += 1
                student = self.db.get_student(student_id)
                self.add_to_face_status(f"✅ Marked: {student['name']}")
        
        messagebox.showinfo("Success", f"Marked attendance for {count} students!")
        self.load_today_attendance()
        self.update_dashboard_stats()
        self.add_activity(f"Auto-marked {count} students via face recognition")
    
    def add_to_face_status(self, text):
        """Add text to face recognition status box"""
        if hasattr(self, 'face_status'):
            self.face_status.insert(tk.END, text + "\n")
            self.face_status.see(tk.END)  # Scroll to bottom
    
    # ========== Email Functions ==========
    
    def email_student_attendance(self):
        """Email attendance to student"""
        student_id = self.attendance_student_var.get().strip()
        
        if not student_id:
            messagebox.showerror("Error", "Select a student first!")
            return
        
        # Get student info
        student = self.db.get_student(student_id)
        if not student or not student.get('email'):
            messagebox.showerror("Error", "Student has no email!")
            return
        
        # Get today's attendance
        today = datetime.date.today().isoformat()
        status = self.status_var.get()
        
        # Try to import email system
        try:
            from email_system import EmailSystem
            emailer = EmailSystem()
            
            success = emailer.send_attendance_email(
                student['email'],
                student['name'],
                today,
                status
            )
            
            if success:
                messagebox.showinfo("Success", f"Email sent to {student['email']}")
                self.add_activity(f"Sent email to {student['name']}")
            else:
                messagebox.showwarning("Warning", "Email system not configured. Configure in email_system.py")
                
        except ImportError:
            messagebox.showinfo("Info", "Email module not available. Create email_system.py")
        except Exception as e:
            messagebox.showerror("Error", f"Email failed: {e}")
    
    # ========== Cloud Backup Functions ==========
    
    def cloud_backup(self):
        """Backup to cloud (local folder for now)"""
        try:
            from cloud_backup import CloudBackup
            
            cloud = CloudBackup()
            success = cloud.backup_today(self.db)
            
            if success:
                messagebox.showinfo("Success", "Cloud backup created in 'cloud_backups' folder!")
                self.add_activity("Created cloud backup")
            else:
                messagebox.showerror("Error", "Cloud backup failed!")
                
        except ImportError:
            messagebox.showinfo("Info", "Cloud backup module not available. Create cloud_backup.py")
        except Exception as e:
            messagebox.showerror("Error", f"Cloud backup failed: {e}")
    
    # ========== Export Functions ==========
    
    def export_today_attendance(self):
        """Export today's attendance to CSV"""
        today = datetime.date.today().isoformat()
        filename = f"attendance_export_{today}.csv"
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=filename
        )
        
        if file_path:
            success, message = self.db.export_attendance_csv(today, file_path)
            if success:
                messagebox.showinfo("Success", message)
                self.add_activity(f"Exported today's attendance to CSV")
            else:
                messagebox.showerror("Error", message)
    
    def export_students(self):
        """Export all students to CSV"""
        filename = "students_export.csv"
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=filename
        )
        
        if file_path:
            success, message = self.db.export_students_csv(file_path)
            if success:
                messagebox.showinfo("Success", message)
                self.add_activity("Exported all students to CSV")
            else:
                messagebox.showerror("Error", message)
    
    def export_report_csv(self):
        """Export current report to CSV"""
        # Get data from report treeview
        items = self.report_tree.get_children()
        if not items:
            messagebox.showwarning("No Data", "No report data to export!")
            return
        
        filename = f"report_export_{datetime.date.today().isoformat()}.csv"
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=filename
        )
        
        if file_path:
            try:
                with open(file_path, 'w', newline='', encoding='utf-8') as f:
                    writer = csv.writer(f)
                    
                    # Write header
                    columns = []
                    for col in self.report_tree['columns']:
                        columns.append(self.report_tree.heading(col)['text'])
                    writer.writerow(columns)
                    
                    # Write data
                    for item in items:
                        values = self.report_tree.item(item, 'values')
                        writer.writerow(values)
                
                messagebox.showinfo("Success", f"Report exported to {file_path}")
                self.add_activity("Exported report to CSV")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {str(e)}")
    
    def export_report_pdf(self):
        """Export report to PDF (placeholder)"""
        messagebox.showinfo("Info", "PDF export feature will be implemented in next update")
    
    def export_all_data(self):
        """Export all data (students and attendance)"""
        # Export students
        students_file = "exports/all_students.csv"
        success1, message1 = self.db.export_students_csv(students_file)
        
        # Export today's attendance
        today = datetime.date.today().isoformat()
        attendance_file = f"exports/all_attendance_{today}.csv"
        success2, message2 = self.db.export_attendance_csv(today, attendance_file)
        
        if success1 or success2:
            message = ""
            if success1:
                message += f"Students exported to {students_file}\n"
            if success2:
                message += f"Attendance exported to {attendance_file}\n"
            messagebox.showinfo("Success", message)
            self.add_activity("Exported all data")
        else:
            messagebox.showerror("Error", "Export failed")
    
    def backup_database(self):
        """Backup database"""
        success, message = self.db.backup_database()
        if success:
            messagebox.showinfo("Success", message)
            self.add_activity("Created database backup")
        else:
            messagebox.showerror("Error", message)
    
    def restore_database(self):
        """Restore database from backup (placeholder)"""
        messagebox.showinfo("Info", "Database restore feature will be implemented in next update")
    
    def save_settings(self):
        """Save application settings"""
        theme = self.theme_var.get()
        
        # Save to database
        self.db.set_setting('theme', theme)
        
        self.settings_status.config(text="Settings saved successfully!")
        self.add_activity("Saved application settings")
    
    def clear_today_attendance(self):
        """Clear all today's attendance"""
        confirm = messagebox.askyesno(
            "Confirm Clear",
            "Are you sure you want to clear all attendance records for today?\n\n"
            "This action cannot be undone."
        )
        
        if confirm:
            # This would require a new method in database class
            messagebox.showinfo("Info", "This feature will be implemented in the next update")
    
    # ========== Dashboard Actions ==========
    
    def mark_attendance_quick(self):
        """Quick action: Mark attendance"""
        self.notebook.select(self.attendance_tab)
    
    def add_student_quick(self):
        """Quick action: Add student"""
        self.notebook.select(self.registration_tab)
    
    def view_report_quick(self):
        """Quick action: View report"""
        self.notebook.select(self.reports_tab)
    
    def refresh_dashboard(self):
        """Refresh dashboard data"""
        self.update_dashboard_stats()
        self.load_recent_students()
        self.load_today_attendance()
        self.add_activity("Refreshed dashboard")
    
    def add_activity(self, activity):
        """Add activity to activity log"""
        timestamp = datetime.datetime.now().strftime("%H:%M:%S")
        self.activity_list.insert(0, f"[{timestamp}] {activity}")
        
        # Keep only last 20 activities
        if self.activity_list.size() > 20:
            self.activity_list.delete(20, tk.END)
    
    # ========== Utility Methods ==========
    
    def get_current_datetime(self):
        """Get current date and time formatted"""
        now = datetime.datetime.now()
        return now.strftime("%A, %B %d, %Y | %I:%M:%S %p")
    
    def update_datetime(self):
        """Update date/time display"""
        self.date_time_label.config(text=self.get_current_datetime())
        self.root.after(1000, self.update_datetime)  # Update every second
    
    def set_status(self, message, is_error=False):
        """Set status bar message"""
        color = "red" if is_error else "black"
        self.status_bar.config(text=message, foreground=color)
    
    def on_closing(self):
        """Handle window closing"""
        if messagebox.askokcancel("Quit", "Do you want to quit the application?"):
            # Perform cleanup if needed
            self.root.destroy()

# ========== Main Application ==========

def main():
    """Main application entry point"""
    # Create necessary directories
    os.makedirs('exports', exist_ok=True)
    os.makedirs('backups', exist_ok=True)
    os.makedirs('faces', exist_ok=True)
    os.makedirs('cloud_backups', exist_ok=True)
    
    # Create main window
    root = tk.Tk()
    
    # Create application instance
    app = AttendanceSystemGUI(root)
    
    # Run application
    root.mainloop()

if __name__ == "__main__":
    main()