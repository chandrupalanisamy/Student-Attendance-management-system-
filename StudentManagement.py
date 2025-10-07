import tkinter as tk
from tkinter import ttk 
from PIL import ImageTk, Image
from tkinter import messagebox
from tkinter import filedialog
import ttkthemes
import pymysql
import time
import pandas as pd
from datetime import datetime
import os
from calendar import monthrange

class AttendanceSystem:
    def __init__(self):
        self.conn = None
        self.cursor = None
        self.current_date = None
        self.current_time = None
        self.window = ttkthemes.ThemedTk()
        self.setup_gui()
        
    def setup_gui(self):
        # Window configuration
        self.window.get_themes()
        self.window.set_theme('breeze')
        self.window.geometry('1300x800+275+100')
        self.window.resizable(0, 0)
        self.window.title('Attendance Management System')
        self.window.configure(bg='#3498db')

        # Set window icon
        try:
            icon_path = os.path.join(os.path.dirname(__file__), 'C:/Users/CHANDRU/Documents/python back end files/project python creative feast/icon.png')
            self.icon = ImageTk.PhotoImage(file=icon_path)
            self.window.iconphoto(False, self.icon)
        except Exception as e:
            print(f"Could not load icon: {e}")

        # Clock label
        self.datetime_label = tk.Label(self.window, font=('Comic Sans MS', 15, 'bold'), 
                                       bg='#3498db', fg='#ecf0f1')
        self.datetime_label.place(x=47, y=10)
        self.update_clock()

        # Title label
        self.name_label = tk.Label(self.window, text='ATTENDANCE MANAGEMENT SYSTEM', 
                                 font=('Microsoft Sans Serif', 20, 'bold'), width=40, 
                                 bg='#2f3c7e', fg='#ecf0f1')
        self.name_label.place(x=300, y=20)

        # Connect database button
        self.connect_button = ttk.Button(self.window, text='Connect Database', 
                                       cursor='hand2', command=self.connect_database)
        self.connect_button.place(x=1100, y=20)

        # Left frame with buttons
        self.setup_left_frame()
        
        # Right frame with attendance table
        self.setup_right_frame()

    def setup_left_frame(self):
        left_frame = tk.Frame(self.window, bg='#3498db')
        left_frame.place(x=25, y=80, width=350, height=650)

        # Logo (handled with error checking)
        try:
            logo_path = os.path.join(os.path.dirname(__file__), 'C:/Users/CHANDRU/Downloads/logo_100x100.png')
            self.logo_img = ImageTk.PhotoImage(file=logo_path)
            logo_label = tk.Label(left_frame, image=self.logo_img, bg='#9f00c5')
            logo_label.grid(row=0, column=0, padx=20, pady=10)
        except Exception as e:
            print(f"Could not load logo: {e}")
            logo_label = tk.Label(left_frame, text="Attendance System", 
                                font=('Comic Sans MS', 16, 'bold'), 
                                bg='#9f00c5', fg='white')
            logo_label.grid(row=0, column=0, padx=20, pady=10)

        # Button configurations with colors
        button_configs = [
            ('Add Student', '#4CAF50', 'white', lambda: self.label_entry_data('Add Student Record', 'ADD', self.add_student)),
            ('Update Student', '#2196F3', 'white', lambda: self.label_entry_data('Update Student Record', 'UPDATE', self.update_student)),
            ('Delete Student', '#F44336', 'white', self.delete_student),
            ('Search Student', '#673AB7', 'white', lambda: self.label_entry_data('Search Student Record', 'SEARCH', self.search_student)),
            ('Show All Students', '#607D8B', 'white', self.show_students),
            ('Export to Excel', '#FF9800', 'white', self.export_data),
            ('Monthly Report', '#9C27B0', 'white', self.generate_monthly_report),
            ('Clear Fields', '#9E9E9E', 'white', self.clear_table),
            ('Take Attendance', '#009688', 'white', self.take_todays_attendance),
            ('EXIT', '#795548', 'white', self.exit_system)
        ]

        for i, (text, bg_color, fg_color, command) in enumerate(button_configs, start=1):
            btn = tk.Button(left_frame, text=text, cursor='hand2', width=25,
                          bg=bg_color, fg=fg_color, font=('Arial', 10, 'bold'),
                          relief='raised', borderwidth=2,
                          state='disabled' if i < len(button_configs) else 'normal', 
                          command=command)
            btn.grid(row=i, column=0, padx=20, pady=10 if i < len(button_configs) else 20)
            
            # Store buttons as attributes for later enabling
            setattr(self, f'{text.lower().replace(" ", "_")}_button', btn)

    def setup_right_frame(self):
        right_frame = tk.Frame(self.window, bg='white')
        right_frame.place(x=300, y=80, width=950, height=650)

        # Scrollbars
        scroll_bar_x = tk.Scrollbar(right_frame, orient='horizontal') 
        scroll_bar_y = tk.Scrollbar(right_frame, orient='vertical') 

        # Student table with additional fields
        self.student_table = ttk.Treeview(right_frame, 
                                         columns=('Student ID', 'Student Name', 'Class', 'Section', 
                                                 'Gender', 'Date of Birth', 'Phone', 'Address'),
                                         xscrollcommand=scroll_bar_x.set, 
                                         yscrollcommand=scroll_bar_y.set)

        # Configure scrollbars
        scroll_bar_x.config(command=self.student_table.xview, width=23)
        scroll_bar_y.config(command=self.student_table.yview, width=23)
        scroll_bar_x.pack(side='bottom', fill='x')
        scroll_bar_y.pack(side='right', fill='y')

        self.student_table.pack(fill='both', expand=1)

        # Configure table headings
        columns = ('Student ID', 'Student Name', 'Class', 'Section', 
                  'Gender', 'Date of Birth', 'Phone', 'Address')
        for col in columns:
            self.student_table.heading(col, text=col)

        self.student_table.config(show='headings')

        # Configure column widths
        col_widths = {
            'Student ID': 110,
            'Student Name': 150,
            'Class': 70,
            'Section': 70,
            'Gender': 80,
            'Date of Birth': 110,
            'Phone': 120,
            'Address': 200
        }
        
        for col, width in col_widths.items():
            self.student_table.column(col, anchor='center', width=width)

        # Style the table
        style = ttk.Style()
        style.configure('Treeview', rowheight=30, font=('aerial', 11), 
                       foreground='#9f00c5', background='#f5f5f5')
        style.configure('Treeview.Heading', font=('Roboto', 12, 'bold'), 
                       foreground='#080808')

    def update_clock(self):
        self.current_date = time.strftime('%Y-%m-%d')  # Changed to YYYY-MM-DD format for database compatibility
        self.current_time = time.strftime('%I:%M:%S %p')
        self.datetime_label.config(text=f'Date: {self.current_date}\nTime: {self.current_time}')
        self.datetime_label.after(1000, self.update_clock)

    def connect_database(self):
        def connect():
            host = hostname_entry.get().strip()
            user = username_entry.get().strip()
            password = password_entry.get().strip()

            if not host or not user:
                messagebox.showerror("ERROR", "Host Name and User Name are required!", 
                                    parent=connect_window)
                return

            try:
                # Establish connection
                self.conn = pymysql.connect(
                    host=host,
                    user=user,
                    password=password,
                    charset='utf8mb4',
                    cursorclass=pymysql.cursors.DictCursor
                )
                self.cursor = self.conn.cursor()

                # Create database and tables if they don't exist
                self.cursor.execute("CREATE DATABASE IF NOT EXISTS attendance_management")
                self.cursor.execute("USE attendance_management")

                # Students table with additional fields
                self.cursor.execute('''CREATE TABLE IF NOT EXISTS students (
                    student_id VARCHAR(20) PRIMARY KEY,
                    student_name VARCHAR(50) NOT NULL,
                    class VARCHAR(30),
                    section VARCHAR(10),
                    gender VARCHAR(10),
                    date_of_birth DATE,
                    phone VARCHAR(20),
                    address VARCHAR(200),
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )''')

                # Attendance table
                self.cursor.execute('''CREATE TABLE IF NOT EXISTS attendance (
                    attendance_id INT AUTO_INCREMENT PRIMARY KEY,
                    student_id VARCHAR(20) NOT NULL,
                    student_name VARCHAR(50) NOT NULL,
                    date DATE NOT NULL,
                    status ENUM('Present', 'Absent', 'Late', 'Excused') NOT NULL,
                    recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (student_id) REFERENCES students(student_id),
                    UNIQUE KEY (student_id, date)
                )''')

                # Add some sample students if table is empty
                self.cursor.execute("SELECT COUNT(*) FROM students")
                if self.cursor.fetchone()['COUNT(*)'] == 0:
                    sample_students = [
                        ('S001', 'John Doe', '10', 'A', 'Male', '2005-03-15', '1234567890', '123 Main St'),
                        ('S002', 'Jane Smith', '10', 'A', 'Female', '2005-06-20', '2345678901', '456 Oak Ave'),
                        ('S003', 'Robert Johnson', '11', 'B', 'Male', '2004-11-05', '3456789012', '789 Pine Rd'),
                        ('S004', 'Emily Davis', '11', 'B', 'Female', '2004-09-12', '4567890123', '321 Elm St'),
                        ('S005', 'Michael Wilson', '12', 'C', 'Male', '2003-07-25', '5678901234', '654 Maple Dr')
                    ]
                    self.cursor.executemany(
                        "INSERT INTO students (student_id, student_name, class, section, gender, date_of_birth, phone, address) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)",
                        sample_students
                    )
                    
                    # Add some sample attendance records
                    sample_attendance = [
                        ('S001', 'John Doe', '2023-01-01', 'Present'),
                        ('S002', 'Jane Smith', '2023-01-01', 'Present'),
                        ('S003', 'Robert Johnson', '2023-01-01', 'Late'),
                        ('S004', 'Emily Davis', '2023-01-01', 'Present'),
                        ('S005', 'Michael Wilson', '2023-01-01', 'Absent'),
                    ]
                    self.cursor.executemany(
                        "INSERT INTO attendance (student_id, student_name, date, status) VALUES (%s, %s, %s, %s)",
                        sample_attendance
                    )
                    
                    self.conn.commit()

                messagebox.showinfo("SUCCESS", "Database Connected & Ready to Use!", 
                                   parent=connect_window)
                connect_window.destroy()
                self.enable_buttons()
                self.show_students()

            except pymysql.Error as e:
                messagebox.showerror("ERROR", f"Database Connection Failed!\n{e}", 
                                   parent=connect_window)
                if self.conn:
                    self.conn.close()

        # Create connection window
        connect_window = tk.Toplevel(self.window)
        connect_window.grab_set()
        connect_window.geometry('470x250+700+350')
        connect_window.configure(bg='#a713da')
        connect_window.title('Database Connection')
        connect_window.resizable(0, 0)

        # Hostname
        tk.Label(connect_window, text='Host Name', font=('Comic Sans MS', 13, 'bold'), 
                bg='#a713da', fg='white').grid(row=0, column=0, padx=30)
        hostname_entry = tk.Entry(connect_window, font=('Comic Sans MS', 13, 'bold'), bd=2)
        hostname_entry.grid(row=0, column=1, padx=40, pady=10)
        hostname_entry.insert(0, 'localhost')  # Default value

        # Username
        tk.Label(connect_window, text='User Name', font=('Comic Sans MS', 13, 'bold'), 
                bg='#a713da', fg='white').grid(row=1, column=0, padx=30)
        username_entry = tk.Entry(connect_window, font=('Comic Sans MS', 13, 'bold'), bd=2)
        username_entry.grid(row=1, column=1, padx=40, pady=10)
        username_entry.insert(0, 'root')  # Default value

        # Password
        tk.Label(connect_window, text='Password', font=('Comic Sans MS', 13, 'bold'), 
                bg='#a713da', fg='white').grid(row=2, column=0, padx=30)
        password_entry = tk.Entry(connect_window, font=('Comic Sans MS', 13, 'bold'), 
                                 bd=2, show="*")
        password_entry.grid(row=2, column=1, padx=40, pady=10)

        # Connect button
        ttk.Button(connect_window, text='Connect', command=connect).grid(row=3, column=1, pady=10)

    def enable_buttons(self):
        """Enable all feature buttons after successful database connection"""
        buttons = [
            'add_student_button',
            'update_student_button',
            'delete_student_button',
            'search_student_button',
            'show_all_students_button',
            'export_to_excel_button',
            'monthly_report_button',
            'clear_fields_button',
            'take_attendance_button'
        ]
        
        for btn_name in buttons:
            button = getattr(self, btn_name)
            button.config(state='normal')

    def label_entry_data(self, title, button_text, cmd):
        """Common function for student data entry forms"""
        self.entry_window = tk.Toplevel(self.window)
        self.entry_window.geometry('600x500+400+150')
        self.entry_window.grab_set()
        self.entry_window.resizable(0, 0)
        self.entry_window.title(title)
        self.entry_window.configure(bg='#a713da')
        
        if hasattr(self, 'icon'):
            self.entry_window.iconphoto(False, self.icon)

        # Form fields
        fields = [
            ('Student ID', 'student_id_entry'),
            ('Student Name', 'student_name_entry'),
            ('Class', 'class_entry'),
            ('Section', 'section_entry'),
            ('Gender', 'gender_entry'),
            ('Date of Birth (YYYY-MM-DD)', 'dob_entry'),
            ('Phone Number', 'phone_entry'),
            ('Address', 'address_entry')
        ]

        for i, (label_text, attr_name) in enumerate(fields):
            tk.Label(self.entry_window, text=label_text, font=('Comic Sans MS', 12, 'bold'), 
                    bg='#a713da', fg='#080808').grid(row=i, column=0, padx=20, pady=10, sticky='w')
            
            if label_text == 'Gender':
                # Use combobox for gender
                entry = ttk.Combobox(self.entry_window, font=('Comic Sans MS', 12), 
                                   values=['Male', 'Female', 'Other'], state='readonly')
                entry.set('Male')
            else:
                # Regular entry field
                entry = tk.Entry(self.entry_window, font=('Comic Sans MS', 12), 
                               fg='#a713da', width=25)
                
                # Set default values for class and section
                if label_text == 'Class':
                    entry.insert(0, '10')
                elif label_text == 'Section':
                    entry.insert(0, 'A')
            
            entry.grid(row=i, column=1, padx=10, pady=10)
            setattr(self, attr_name, entry)

        # For address, make a larger text box
        self.address_entry = tk.Text(self.entry_window, font=('Comic Sans MS', 12), 
                                   fg='#a713da', width=30, height=3)
        self.address_entry.grid(row=fields.index(('Address', 'address_entry')), column=1, padx=10, pady=10)

        # Button
        ttk.Button(self.entry_window, text=button_text, command=cmd).grid(
            row=len(fields), column=1, padx=10, pady=20, sticky='e')

        # For updating, populate fields with selected record
        if title == 'Update Student Record':
            try:
                selected = self.student_table.focus()
                values = self.student_table.item(selected, 'values')
                
                if not values:
                    raise ValueError("No record selected")
                
                # Set all field values
                self.student_id_entry.insert(0, values[0])
                self.student_name_entry.insert(0, values[1])
                self.class_entry.insert(0, values[2])
                self.section_entry.insert(0, values[3])
                self.gender_entry.set(values[4])
                self.dob_entry.insert(0, values[5])
                self.phone_entry.insert(0, values[6])
                self.address_entry.insert('1.0', values[7])
                
                self.student_id_entry.config(state='disabled')  # Don't allow changing ID
            except Exception as e:
                messagebox.showerror('ERROR', f'Select a record to update: {e}', parent=self.entry_window)
                self.entry_window.destroy()

    def add_student(self):
        """Add new student record"""
        # Get all field values
        student_id = self.student_id_entry.get().strip()
        student_name = self.student_name_entry.get().strip()
        class_ = self.class_entry.get().strip()
        section = self.section_entry.get().strip()
        gender = self.gender_entry.get().strip()
        dob = self.dob_entry.get().strip()
        phone = self.phone_entry.get().strip()
        address = self.address_entry.get('1.0', 'end').strip()

        # Validate required fields
        if not all([student_id, student_name, class_, section, gender]):
            messagebox.showerror('ERROR', 'Student ID, Name, Class, Section and Gender are required!', 
                               parent=self.entry_window)
            return

        try:
            # Validate date format if provided
            if dob:
                datetime.strptime(dob, '%Y-%m-%d')
            
            # Insert new student
            query = '''INSERT INTO students 
                      (student_id, student_name, class, section, gender, date_of_birth, phone, address) 
                      VALUES (%s, %s, %s, %s, %s, %s, %s, %s)'''
            
            self.cursor.execute(query, (student_id, student_name, class_, section, 
                                      gender, dob or None, phone or None, address or None))
            self.conn.commit()
            
            if messagebox.askyesno('SUCCESS', 'Student added successfully. Clear form?', 
                                  parent=self.entry_window):
                # Clear all fields
                self.student_id_entry.delete(0, 'end')
                self.student_name_entry.delete(0, 'end')
                self.class_entry.delete(0, 'end')
                self.class_entry.insert(0, '10')
                self.section_entry.delete(0, 'end')
                self.section_entry.insert(0, 'A')
                self.gender_entry.set('Male')
                self.dob_entry.delete(0, 'end')
                self.phone_entry.delete(0, 'end')
                self.address_entry.delete('1.0', 'end')
            
            self.show_students()
            
        except ValueError:
            messagebox.showerror('ERROR', 'Invalid date format (use YYYY-MM-DD)', 
                               parent=self.entry_window)
        except pymysql.IntegrityError as e:
            if 'duplicate' in str(e).lower():
                messagebox.showerror('ERROR', 'Student ID already exists!', 
                                   parent=self.entry_window)
            else:
                messagebox.showerror('ERROR', f'Database error: {e}', parent=self.entry_window)
        except Exception as e:
            messagebox.showerror('ERROR', f'An error occurred: {e}', parent=self.entry_window)

    def update_student(self):
        """Update existing student record"""
        # Get all field values
        student_id = self.student_id_entry.get().strip()
        student_name = self.student_name_entry.get().strip()
        class_ = self.class_entry.get().strip()
        section = self.section_entry.get().strip()
        gender = self.gender_entry.get().strip()
        dob = self.dob_entry.get().strip()
        phone = self.phone_entry.get().strip()
        address = self.address_entry.get('1.0', 'end').strip()

        # Validate required fields
        if not all([student_id, student_name, class_, section, gender]):
            messagebox.showerror('ERROR', 'Student ID, Name, Class, Section and Gender are required!', 
                               parent=self.entry_window)
            return

        try:
            # Validate date format if provided
            if dob:
                datetime.strptime(dob, '%Y-%m-%d')
            
            # Update student record
            query = '''UPDATE students 
                      SET student_name=%s, class=%s, section=%s, gender=%s, 
                          date_of_birth=%s, phone=%s, address=%s
                      WHERE student_id=%s'''
            
            self.cursor.execute(query, (student_name, class_, section, gender,
                                      dob or None, phone or None, address or None,
                                      student_id))
            self.conn.commit()
            
            messagebox.showinfo('SUCCESS', 'Student updated successfully', 
                              parent=self.entry_window)
            self.entry_window.destroy()
            self.show_students()
            
        except ValueError:
            messagebox.showerror('ERROR', 'Invalid date format (use YYYY-MM-DD)', 
                               parent=self.entry_window)
        except Exception as e:
            messagebox.showerror('ERROR', f'Update failed: {e}', parent=self.entry_window)

    def delete_student(self):
        """Delete selected student record"""
        try:
            selected = self.student_table.focus()
            if not selected:
                raise ValueError("No record selected")
                
            values = self.student_table.item(selected, 'values')
            student_id, student_name = values[0], values[1]
            
            if messagebox.askyesno('CONFIRM', f'Delete student {student_name} ({student_id})?\nThis will also delete all attendance records for this student.'):
                # First delete attendance records to maintain referential integrity
                self.cursor.execute("DELETE FROM attendance WHERE student_id=%s", (student_id,))
                # Then delete the student
                self.cursor.execute("DELETE FROM students WHERE student_id=%s", (student_id,))
                self.conn.commit()
                messagebox.showinfo('SUCCESS', 'Student record deleted')
                self.show_students()
                
        except Exception as e:
            messagebox.showerror('ERROR', f'Failed to delete: {e}')

    def search_student(self):
        """Search student records"""
        search_term = f"%{self.student_id_entry.get()}%"
        
        query = '''SELECT student_id, student_name, class, section, gender, 
                          date_of_birth, phone, address
                   FROM students 
                   WHERE student_id LIKE %s OR student_name LIKE %s OR class LIKE %s 
                         OR section LIKE %s OR phone LIKE %s OR address LIKE %s
                   ORDER BY class, section, student_name'''
        
        try:
            self.cursor.execute(query, (search_term, search_term, search_term, 
                                      search_term, search_term, search_term))
            results = self.cursor.fetchall()
            
            self.student_table.delete(*self.student_table.get_children())
            
            for row in results:
                self.student_table.insert('', 'end', values=(
                    row['student_id'],
                    row['student_name'],
                    row['class'],
                    row['section'],
                    row['gender'],
                    row['date_of_birth'],
                    row['phone'],
                    row['address']
                ))
                
            if not results:
                messagebox.showinfo('INFO', 'No matching records found', 
                                  parent=self.entry_window)
                
        except Exception as e:
            messagebox.showerror('ERROR', f'Search failed: {e}')

    def show_students(self):
        """Display all student records"""
        try:
            self.cursor.execute('''SELECT student_id, student_name, class, section, 
                                          gender, date_of_birth, phone, address
                                   FROM students 
                                   ORDER BY class, section, student_name''')
            records = self.cursor.fetchall()
            
            self.student_table.delete(*self.student_table.get_children())
            
            for row in records:
                self.student_table.insert('', 'end', values=(
                    row['student_id'],
                    row['student_name'],
                    row['class'],
                    row['section'],
                    row['gender'],
                    row['date_of_birth'],
                    row['phone'],
                    row['address']
                ))
                
        except Exception as e:
            messagebox.showerror('ERROR', f'Failed to load students: {e}')

    def clear_table(self):
        """Clear the student table view"""
        self.student_table.delete(*self.student_table.get_children())

    def export_data(self):
        """Export student data to Excel"""
        path = filedialog.asksaveasfilename(
            defaultextension='.xlsx',
            filetypes=[('Excel Files', '*.xlsx'), ('CSV Files', '*.csv'), ('All Files', '*.*')],
            title='Save Student Data'
        )
        
        if not path:  # User cancelled
            return
            
        try:
            # Get all data from database
            self.cursor.execute('''SELECT student_id, student_name, class, section, 
                                         gender, date_of_birth, phone, address
                                  FROM students 
                                  ORDER BY class, section, student_name''')
            data = self.cursor.fetchall()
            
            # Convert to DataFrame and save
            df = pd.DataFrame(data, columns=['Student ID', 'Student Name', 'Class', 'Section', 
                                           'Gender', 'Date of Birth', 'Phone', 'Address'])
            
            if path.endswith('.csv'):
                df.to_csv(path, index=False)
            else:
                df.to_excel(path, index=False)
            
            messagebox.showinfo('SUCCESS', f'Data exported to {path}')
            
        except Exception as e:
            messagebox.showerror('ERROR', f'Export failed: {e}')

    def generate_monthly_report(self):
        """Generate monthly attendance report"""
        def generate_report():
            try:
                year = int(year_entry.get())
                month = int(month_entry.get())
                
                # Validate month
                if month < 1 or month > 12:
                    raise ValueError("Month must be between 1 and 12")
                
                # Get all students
                self.cursor.execute("SELECT student_id, student_name, class, section FROM students ORDER BY class, section, student_name")
                students = self.cursor.fetchall()
                
                if not students:
                    messagebox.showinfo("INFO", "No students found in database", parent=report_window)
                    return
                
                # Get all school days in the month (excluding weekends)
                _, num_days = monthrange(year, month)
                school_days = []
                
                for day in range(1, num_days + 1):
                    date = datetime(year, month, day)
                    if date.weekday() < 5:  # 0-4 = Monday-Friday
                        school_days.append(date.strftime('%Y-%m-%d'))
                
                if not school_days:
                    messagebox.showinfo("INFO", "No school days in the selected month", parent=report_window)
                    return
                
                # Create report data
                report_data = []
                
                for student in students:
                    student_id = student['student_id']
                    student_name = student['student_name']
                    class_ = student['class']
                    section = student['section']
                    
                    # Get attendance for this student for the month
                    self.cursor.execute('''SELECT date, status FROM attendance 
                                        WHERE student_id=%s AND date BETWEEN %s AND %s''',
                                    (student_id, f"{year}-{month:02d}-01", f"{year}-{month:02d}-{num_days}"))
                    attendance_records = {rec['date']: rec['status'] for rec in self.cursor.fetchall()}
                    
                    # Calculate attendance stats
                    present_days = 0
                    absent_days = 0
                    late_days = 0
                    excused_days = 0
                    
                    for day in school_days:
                        status = attendance_records.get(day, 'Absent')
                        if status == 'Present':
                            present_days += 1
                        elif status == 'Absent':
                            absent_days += 1
                        elif status == 'Late':
                            late_days += 1
                        elif status == 'Excused':
                            excused_days += 1
                    
                    total_days = len(school_days)
                    attendance_percentage = (present_days / total_days) * 100 if total_days > 0 else 0
                    
                    report_data.append({
                        'Student ID': student_id,
                        'Student Name': student_name,
                        'Class': class_,
                        'Section': section,
                        'Present Days': present_days,
                        'Absent Days': absent_days,
                        'Late Days': late_days,
                        'Excused Days': excused_days,
                        'Total School Days': total_days,
                        'Attendance Percentage': f"{attendance_percentage:.2f}%"
                    })
                
                # Create DataFrame and save to Excel
                df = pd.DataFrame(report_data)
                
                # Ask for save location
                path = filedialog.asksaveasfilename(
                    defaultextension='.xlsx',
                    filetypes=[('Excel Files', '*.xlsx'), ('All Files', '*.*')],
                    title='Save Monthly Report',
                    initialfile=f"Attendance_Report_{year}_{month:02d}.xlsx"
                )
                
                if path:
                    df.to_excel(path, index=False)
                    messagebox.showinfo("SUCCESS", f"Monthly report saved to:\n{path}", parent=report_window)
                    report_window.destroy()
                
            except ValueError as e:
                messagebox.showerror("ERROR", f"Invalid input: {e}", parent=report_window)
            except Exception as e:
                messagebox.showerror("ERROR", f"Failed to generate report: {e}", parent=report_window)
        
        # Create report window
        report_window = tk.Toplevel(self.window)
        report_window.geometry('400x300+500+300')
        report_window.grab_set()
        report_window.title('Monthly Attendance Report')
        report_window.resizable(0, 0)
        
        # Current date
        current_date = datetime.now()
        
        # Year selection
        tk.Label(report_window, text='Year:', font=('Arial', 12)).pack(pady=10)
        year_entry = ttk.Combobox(report_window, values=list(range(current_date.year-5, current_date.year+1)), 
                                 font=('Arial', 12), state='readonly')
        year_entry.set(current_date.year)
        year_entry.pack()
        
        # Month selection
        tk.Label(report_window, text='Month:', font=('Arial', 12)).pack(pady=10)
        month_entry = ttk.Combobox(report_window, values=list(range(1, 13)), 
                                  font=('Arial', 12), state='readonly')
        month_entry.set(current_date.month)
        month_entry.pack()
        
        # Generate button
        ttk.Button(report_window, text='Generate Report', command=generate_report).pack(pady=20)

    def take_todays_attendance(self):
        """Special interface for taking today's attendance"""
        today = self.current_date
        
        # Create window
        today_window = tk.Toplevel(self.window)
        today_window.geometry('800x600+300+120')
        today_window.grab_set()
        today_window.resizable(0, 0)
        today_window.title(f"Today's Attendance ({today})")
        today_window.configure(bg='#a713da')
        
        if hasattr(self, 'icon'):
            today_window.iconphoto(False, self.icon)

        # Header
        tk.Label(today_window, text=f"Today's Attendance: {today}", 
                font=('Comic Sans MS', 16, 'bold'), 
                bg='#a713da', fg='white').pack(pady=10)

        # Container frame with scrollbar
        container = tk.Frame(today_window, bg='white')
        container.pack(fill='both', expand=True, padx=20, pady=10)

        canvas = tk.Canvas(container, bg='white')
        scrollbar = ttk.Scrollbar(container, orient='vertical', command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg='white')

        scrollable_frame.bind(
            '<Configure>',
            lambda e: canvas.configure(scrollregion=canvas.bbox('all'))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor='nw')
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side='left', fill='both', expand=True)
        scrollbar.pack(side='right', fill='y')

        try:
            # Get all students
            self.cursor.execute('''SELECT student_id, student_name, class, section 
                                 FROM students 
                                 ORDER BY class, section, student_name''')
            students = self.cursor.fetchall()
            
            if not students:
                messagebox.showinfo('INFO', 'No students found in database', 
                                  parent=today_window)
                today_window.destroy()
                return
                
            # Get existing attendance for today
            self.cursor.execute('''SELECT student_id, status FROM attendance 
                                 WHERE date=%s''', (today,))
            existing_attendance = {rec['student_id']: rec['status'] for rec in self.cursor.fetchall()}
            
            # Create radio buttons for each student
            self.attendance_vars = {}
            
            for student in students:
                frame = tk.Frame(scrollable_frame, bg='white')
                frame.pack(fill='x', padx=10, pady=5)
                
                tk.Label(frame, 
                        text=f"{student['student_id']} - {student['student_name']} ({student['class']}/{student['section']})", 
                        font=('Roboto', 12), 
                        bg='white').pack(side='left', padx=10)
                
                # Set default status to existing or 'Present'
                default_status = existing_attendance.get(student['student_id'], 'Present')
                var = tk.StringVar(value=default_status)
                self.attendance_vars[student['student_id']] = var
                
                for status in ['Present', 'Absent', 'Late', 'Excused']:
                    tk.Radiobutton(frame, text=status, variable=var, value=status, 
                                  bg='white').pack(side='left', padx=5)

            # Submit button
            def submit_attendance():
                try:
                    for student_id, var in self.attendance_vars.items():
                        # Get student name
                        self.cursor.execute('''SELECT student_name FROM students 
                                             WHERE student_id=%s''', 
                                          (student_id,))
                        student_name = self.cursor.fetchone()['student_name']
                        
                        # Check if record exists
                        self.cursor.execute('''SELECT 1 FROM attendance 
                                             WHERE student_id=%s AND date=%s''', 
                                          (student_id, today))
                        exists = self.cursor.fetchone()
                        
                        if exists:
                            # Update existing
                            self.cursor.execute('''UPDATE attendance 
                                                 SET status=%s 
                                                 WHERE student_id=%s AND date=%s''', 
                                              (var.get(), student_id, today))
                        else:
                            # Insert new
                            self.cursor.execute('''INSERT INTO attendance 
                                                 (student_id, student_name, date, status) 
                                                 VALUES (%s, %s, %s, %s)''', 
                                              (student_id, student_name, today, var.get()))
                    
                    self.conn.commit()
                    messagebox.showinfo('SUCCESS', "Today's attendance saved!", 
                                       parent=today_window)
                    today_window.destroy()
                    
                except Exception as e:
                    messagebox.showerror('ERROR', f'Failed to save attendance: {e}', 
                                       parent=today_window)
            
            ttk.Button(today_window, text="Submit Today's Attendance", 
                      command=submit_attendance).pack(pady=20)
            
        except Exception as e:
            messagebox.showerror('ERROR', f'Failed to load students: {e}', 
                               parent=today_window)
            today_window.destroy()

    def exit_system(self):
        """Clean up and exit the application"""
        if messagebox.askyesno('CONFIRM', 'Are you sure you want to exit?'):
            try:
                if self.conn:
                    self.conn.close()
            except:
                pass
            self.window.destroy()

    def run(self):
        """Run the application"""
        self.window.mainloop()


if __name__ == '__main__':
    app = AttendanceSystem()
    app.run()
