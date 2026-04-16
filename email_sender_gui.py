import customtkinter as ctk
from tkinter import ttk, filedialog, messagebox
import smtplib
import csv
import json
import os
import re
import time
import threading
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Set appearance mode
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

HISTORY_FILE = "email_history.json"
SCHEDULE_FILE = "scheduled_emails.json"

class EmailSenderApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Bulk Email Sender - HK Academy")
        self.root.geometry("1300x750")
        self.root.minsize(900, 550)
        
        # Colors
        self.bg = "#f3f3f3"
        self.accent = "#0078d4"
        
        # Data
        self.contacts = []
        self.template = ""
        self.attachment_path = None
        
        self.setup_ui()
        self.load_history()
        self.check_scheduled_emails()
        
        self.root.mainloop()
    
    def clear_form_fields(self):
        """Clear all form fields after sending"""
        self.recipient_entry.delete(0, "end")
        self.subject_entry.delete(0, "end")
        self.message_text.delete("1.0", "end")
        self.attachment_path = None
        self.attach_label.configure(text="No file attached")
        self.schedule_var.set(False)
        if hasattr(self, 'schedule_frame'):
            self.schedule_frame.pack_forget()
        if hasattr(self, 'date_entry'):
            self.date_entry.delete(0, "end")
        if hasattr(self, 'time_entry'):
            self.time_entry.delete(0, "end")
        self.progress.set(0)
    
    def setup_ui(self):
        self.root.configure(fg_color=self.bg)
        
        # Main container
        main_container = ctk.CTkFrame(self.root, fg_color="transparent")
        main_container.pack(fill="both", expand=True, padx=15, pady=15)
        
        # Two columns
        columns_frame = ctk.CTkFrame(main_container, fg_color="transparent")
        columns_frame.pack(fill="both", expand=True)
        
        # ===== LEFT PANEL =====
        left = ctk.CTkFrame(columns_frame, corner_radius=12, fg_color="white")
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))
        
        # Left panel scrollable area
        left_scroll = ctk.CTkScrollableFrame(left, fg_color="transparent")
        left_scroll.pack(fill="both", expand=True)
        
        # Header
        header = ctk.CTkLabel(left_scroll, text="New Email", 
                               font=ctk.CTkFont(size=22, weight="bold"),
                               text_color="#202124")
        header.pack(anchor="w", padx=25, pady=(25, 15))
        
        # Form
        form = ctk.CTkFrame(left_scroll, fg_color="transparent")
        form.pack(fill="both", expand=True, padx=25, pady=5)
        
        # From
        row1 = ctk.CTkFrame(form, fg_color="transparent")
        row1.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(row1, text="From", font=ctk.CTkFont(size=12),
                    text_color="#5f6368", width=100).pack(side="left", anchor="w")
        self.sender_entry = ctk.CTkEntry(row1, placeholder_text="your@gmail.com",
                                          corner_radius=8, height=40)
        self.sender_entry.pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        # App Password
        row2 = ctk.CTkFrame(form, fg_color="transparent")
        row2.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(row2, text="App Password", font=ctk.CTkFont(size=12),
                    text_color="#5f6368", width=100).pack(side="left", anchor="w")
        self.password_entry = ctk.CTkEntry(row2, placeholder_text="16-digit app password",
                                            show="*", corner_radius=8, height=40)
        self.password_entry.pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        # Separator
        sep = ctk.CTkFrame(form, height=1, fg_color="#e0e0e0")
        sep.pack(fill="x", pady=15)
        
        # Send type
        row3 = ctk.CTkFrame(form, fg_color="transparent")
        row3.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(row3, text="Send to", font=ctk.CTkFont(size=12),
                    text_color="#5f6368", width=100).pack(side="left", anchor="w")
        self.send_type = ctk.CTkComboBox(row3, values=["Single person", "Multiple people"],
                                          corner_radius=8, height=40, width=200)
        self.send_type.pack(side="left", padx=(10, 0))
        self.send_type.set("Single person")
        self.send_type.configure(command=self.toggle_type)
        
        # Recipient
        row4 = ctk.CTkFrame(form, fg_color="transparent")
        row4.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(row4, text="To", font=ctk.CTkFont(size=12),
                    text_color="#5f6368", width=100).pack(side="left", anchor="w")
        self.recipient_entry = ctk.CTkEntry(row4, placeholder_text="recipient@example.com",
                                             corner_radius=8, height=40)
        self.recipient_entry.pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        # Subject
        row5 = ctk.CTkFrame(form, fg_color="transparent")
        row5.pack(fill="x", pady=(0, 15))
        ctk.CTkLabel(row5, text="Subject", font=ctk.CTkFont(size=12),
                    text_color="#5f6368", width=100).pack(side="left", anchor="w")
        self.subject_entry = ctk.CTkEntry(row5, placeholder_text="Email subject",
                                           corner_radius=8, height=40)
        self.subject_entry.pack(side="left", fill="x", expand=True, padx=(10, 0))
        
        # Message
        row6 = ctk.CTkFrame(form, fg_color="transparent")
        row6.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(row6, text="Message", font=ctk.CTkFont(size=12),
                    text_color="#5f6368", width=100).pack(side="left", anchor="w")
        self.html_toggle = ctk.CTkSwitch(row6, text="HTML mode")
        self.html_toggle.pack(side="right")
        
        self.message_text = ctk.CTkTextbox(form, corner_radius=8, height=140)
        self.message_text.pack(fill="both", expand=True, pady=(0, 15))
        
        # Attachment
        row7 = ctk.CTkFrame(form, fg_color="transparent")
        row7.pack(fill="x", pady=(0, 10))
        self.attach_label = ctk.CTkLabel(row7, text="No file attached", text_color="#5f6368")
        self.attach_label.pack(side="left")
        ctk.CTkButton(row7, text="Attach File", corner_radius=6, height=32,
                      width=110, command=self.attach_file).pack(side="right")
        
        # Schedule
        row8 = ctk.CTkFrame(form, fg_color="transparent")
        row8.pack(fill="x", pady=(0, 10))
        self.schedule_var = ctk.BooleanVar()
        self.schedule_check = ctk.CTkCheckBox(row8, text="Schedule send",
                                               variable=self.schedule_var,
                                               command=self.toggle_schedule)
        self.schedule_check.pack(side="left")
        
        self.schedule_frame = ctk.CTkFrame(form, fg_color="transparent")
        self.date_entry = ctk.CTkEntry(self.schedule_frame, placeholder_text="YYYY-MM-DD",
                                        corner_radius=8, height=35, width=130)
        self.date_entry.pack(side="left", padx=(0, 10))
        self.time_entry = ctk.CTkEntry(self.schedule_frame, placeholder_text="HH:MM",
                                        corner_radius=8, height=35, width=100)
        self.time_entry.pack(side="left")
        
        # Status
        self.status_label = ctk.CTkLabel(form, text="Ready", text_color="#5f6368")
        self.status_label.pack(anchor="w", pady=(15, 10))
        
        # Progress
        self.progress = ctk.CTkProgressBar(form, corner_radius=8, height=8)
        self.progress.pack(fill="x", pady=(0, 15))
        self.progress.set(0)
        
        # Send button
        self.send_btn = ctk.CTkButton(form, text="Send Email", corner_radius=8,
                                       height=48, font=ctk.CTkFont(size=15, weight="bold"),
                                       fg_color=self.accent, command=self.send_email)
        self.send_btn.pack(fill="x", pady=(0, 25))
        
        # ===== RIGHT PANEL =====
        right = ctk.CTkFrame(columns_frame, corner_radius=12, fg_color="white", width=400)
        right.pack(side="right", fill="both", padx=(8, 0))
        right.pack_propagate(False)
        
        # Use CTkSegmentedButton for tabs (better than CTkTabview)
        self.tab_var = ctk.StringVar(value="Contacts")
        self.tab_bar = ctk.CTkSegmentedButton(right, values=["Contacts", "Template", "History", "Scheduled"],
                                               variable=self.tab_var, command=self.switch_tab)
        self.tab_bar.pack(pady=15, padx=15)
        
        # Tab frames
        self.contacts_frame = ctk.CTkFrame(right, fg_color="transparent")
        self.template_frame = ctk.CTkFrame(right, fg_color="transparent")
        self.history_frame = ctk.CTkFrame(right, fg_color="transparent")
        self.scheduled_frame = ctk.CTkFrame(right, fg_color="transparent")
        
        # Show initial tab
        self.switch_tab("Contacts")
        
        # Setup each tab
        self.setup_contacts_tab(self.contacts_frame)
        self.setup_template_tab(self.template_frame)
        self.setup_history_tab(self.history_frame)
        self.setup_scheduled_tab(self.scheduled_frame)
    
    def switch_tab(self, tab_name):
        """Switch between tabs"""
        # Hide all frames
        self.contacts_frame.pack_forget()
        self.template_frame.pack_forget()
        self.history_frame.pack_forget()
        self.scheduled_frame.pack_forget()
        
        # Show selected frame
        if tab_name == "Contacts":
            self.contacts_frame.pack(fill="both", expand=True, padx=10, pady=10)
        elif tab_name == "Template":
            self.template_frame.pack(fill="both", expand=True, padx=10, pady=10)
        elif tab_name == "History":
            self.history_frame.pack(fill="both", expand=True, padx=10, pady=10)
        elif tab_name == "Scheduled":
            self.scheduled_frame.pack(fill="both", expand=True, padx=10, pady=10)
    
    def setup_contacts_tab(self, parent):
        # Buttons
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(btn_frame, text="Load CSV", corner_radius=6, height=30,
                      command=self.load_contacts).pack(side="left", padx=3)
        ctk.CTkButton(btn_frame, text="Add", corner_radius=6, height=30,
                      command=self.add_contact).pack(side="left", padx=3)
        ctk.CTkButton(btn_frame, text="Delete", corner_radius=6, height=30,
                      fg_color="#d13438", command=self.delete_contact).pack(side="left", padx=3)
        
        # Treeview
        columns = ("Name", "Email", "Company")
        self.contacts_tree = ttk.Treeview(parent, columns=columns, show="headings", height=14)
        
        for col in columns:
            self.contacts_tree.heading(col, text=col)
            self.contacts_tree.column(col, width=110)
        
        self.contacts_tree.pack(fill="both", expand=True, pady=(0, 5))
        
        scroll = ttk.Scrollbar(parent, orient="vertical", command=self.contacts_tree.yview)
        scroll.pack(side="right", fill="y")
        self.contacts_tree.configure(yscrollcommand=scroll.set)
        
        self.contacts_count = ctk.CTkLabel(parent, text="0 contacts", text_color="#5f6368")
        self.contacts_count.pack(pady=(5, 0))
    
    def setup_template_tab(self, parent):
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(btn_frame, text="Load", corner_radius=6, height=30,
                      command=self.load_template).pack(side="left", padx=3)
        ctk.CTkButton(btn_frame, text="Save", corner_radius=6, height=30,
                      command=self.save_template).pack(side="left", padx=3)
        
        self.template_text = ctk.CTkTextbox(parent, corner_radius=8)
        self.template_text.pack(fill="both", expand=True, pady=(0, 5))
        
        info = ctk.CTkLabel(parent, text="{name} {company} {email}", text_color="#5f6368", font=ctk.CTkFont(size=10))
        info.pack(pady=(5, 0))
    
    def setup_history_tab(self, parent):
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(btn_frame, text="Refresh", corner_radius=6, height=30,
                      command=self.load_history).pack(side="left", padx=3)
        ctk.CTkButton(btn_frame, text="Clear", corner_radius=6, height=30,
                      fg_color="#d13438", command=self.clear_history).pack(side="left", padx=3)
        
        columns = ("Date", "Email", "Status")
        self.history_tree = ttk.Treeview(parent, columns=columns, show="headings", height=14)
        
        self.history_tree.heading("Date", text="Date")
        self.history_tree.heading("Email", text="Email")
        self.history_tree.heading("Status", text="Status")
        
        self.history_tree.column("Date", width=100)
        self.history_tree.column("Email", width=150)
        self.history_tree.column("Status", width=70)
        
        self.history_tree.pack(fill="both", expand=True, pady=(0, 5))
        
        scroll = ttk.Scrollbar(parent, orient="vertical", command=self.history_tree.yview)
        scroll.pack(side="right", fill="y")
        self.history_tree.configure(yscrollcommand=scroll.set)
    
    def setup_scheduled_tab(self, parent):
        btn_frame = ctk.CTkFrame(parent, fg_color="transparent")
        btn_frame.pack(fill="x", pady=(0, 10))
        
        ctk.CTkButton(btn_frame, text="Refresh", corner_radius=6, height=30,
                      command=self.load_scheduled).pack(side="left", padx=3)
        
        columns = ("Time", "To", "Status")
        self.scheduled_tree = ttk.Treeview(parent, columns=columns, show="headings", height=14)
        
        self.scheduled_tree.heading("Time", text="Time")
        self.scheduled_tree.heading("To", text="To")
        self.scheduled_tree.heading("Status", text="Status")
        
        self.scheduled_tree.column("Time", width=100)
        self.scheduled_tree.column("To", width=160)
        self.scheduled_tree.column("Status", width=70)
        
        self.scheduled_tree.pack(fill="both", expand=True, pady=(0, 5))
        
        scroll = ttk.Scrollbar(parent, orient="vertical", command=self.scheduled_tree.yview)
        scroll.pack(side="right", fill="y")
        self.scheduled_tree.configure(yscrollcommand=scroll.set)
        
        self.load_scheduled()
    
    # ========== REST OF THE METHODS (same as before) ==========
    
    def toggle_type(self, choice):
        if choice == "Single person":
            self.recipient_entry.configure(state="normal")
        else:
            self.recipient_entry.configure(state="disabled")
            self.recipient_entry.delete(0, "end")
    
    def toggle_schedule(self):
        if self.schedule_var.get():
            self.schedule_frame.pack(fill="x", pady=(5, 0))
        else:
            self.schedule_frame.pack_forget()
    
    def attach_file(self):
        filename = filedialog.askopenfilename(filetypes=[("All files", "*.*")])
        if filename:
            self.attachment_path = filename
            self.attach_label.configure(text=os.path.basename(filename))
    
    def is_valid_email(self, email):
        pattern = r'^[\w\.-]+@[\w\.-]+\.\w+$'
        return re.match(pattern, email) is not None
    
    def load_contacts(self):
        filename = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not filename:
            return
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                self.contacts = []
                for row in reader:
                    if self.is_valid_email(row.get('email', '')):
                        self.contacts.append(row)
            for item in self.contacts_tree.get_children():
                self.contacts_tree.delete(item)
            for c in self.contacts:
                self.contacts_tree.insert("", "end", values=(c.get('name', ''), c.get('email', ''), c.get('company', '')))
            self.contacts_count.configure(text=f"{len(self.contacts)} contacts")
            messagebox.showinfo("Success", f"Loaded {len(self.contacts)} contacts")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def add_contact(self):
        win = ctk.CTkToplevel(self.root)
        win.title("Add Contact")
        win.geometry("400x320")
        win.resizable(False, False)
        
        ctk.CTkLabel(win, text="Name", font=ctk.CTkFont(size=12)).pack(pady=(20, 5))
        name_entry = ctk.CTkEntry(win, corner_radius=8, height=35, width=300)
        name_entry.pack()
        
        ctk.CTkLabel(win, text="Email", font=ctk.CTkFont(size=12)).pack(pady=(15, 5))
        email_entry = ctk.CTkEntry(win, corner_radius=8, height=35, width=300)
        email_entry.pack()
        
        ctk.CTkLabel(win, text="Company", font=ctk.CTkFont(size=12)).pack(pady=(15, 5))
        company_entry = ctk.CTkEntry(win, corner_radius=8, height=35, width=300)
        company_entry.pack()
        
        def save():
            name = name_entry.get().strip()
            email = email_entry.get().strip()
            company = company_entry.get().strip()
            if not name or not email:
                messagebox.showwarning("Warning", "Name and email required")
                return
            if not self.is_valid_email(email):
                messagebox.showwarning("Warning", "Invalid email")
                return
            self.contacts.append({"name": name, "email": email, "company": company})
            self.contacts_tree.insert("", "end", values=(name, email, company))
            self.contacts_count.configure(text=f"{len(self.contacts)} contacts")
            win.destroy()
            messagebox.showinfo("Success", "Contact added")
        
        ctk.CTkButton(win, text="Save", corner_radius=8, height=35,
                      command=save).pack(pady=25)
    
    def delete_contact(self):
        selected = self.contacts_tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Select a contact")
            return
        if messagebox.askyesno("Confirm", "Delete selected contact?"):
            for item in selected:
                values = self.contacts_tree.item(item, 'values')
                self.contacts_tree.delete(item)
                self.contacts = [c for c in self.contacts if c.get('email') != values[1]]
            self.contacts_count.configure(text=f"{len(self.contacts)} contacts")
    
    def load_template(self):
        filename = filedialog.askopenfilename(filetypes=[("Text files", "*.txt"), ("HTML files", "*.html")])
        if not filename:
            return
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.template = f.read()
                self.template_text.delete("1.0", "end")
                self.template_text.insert("1.0", self.template)
            messagebox.showinfo("Success", "Template loaded")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def save_template(self):
        filename = filedialog.asksaveasfilename(defaultextension=".txt", 
                                                 filetypes=[("Text files", "*.txt"), ("HTML files", "*.html")])
        if not filename:
            return
        try:
            content = self.template_text.get("1.0", "end")
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(content)
            self.template = content
            messagebox.showinfo("Success", "Template saved")
        except Exception as e:
            messagebox.showerror("Error", str(e))
    
    def personalize(self, contact):
        if not self.template:
            return ""
        content = self.template
        placeholders = {
            '{name}': contact.get('name', ''),
            '{Name}': contact.get('name', ''),
            '{NAME}': contact.get('name', '').upper(),
            '{company}': contact.get('company', ''),
            '{Company}': contact.get('company', ''),
            '{COMPANY}': contact.get('company', '').upper(),
            '{email}': contact.get('email', ''),
        }
        for ph, val in placeholders.items():
            content = content.replace(ph, str(val))
        return content
    
    def get_subject(self, content):
        lines = content.split('\n')
        for line in lines:
            if line.lower().startswith('subject:'):
                return line.replace('Subject:', '').replace('subject:', '').strip()
        return "Welcome"
    
    def remove_subject(self, content):
        lines = content.split('\n')
        result = []
        skip = False
        for line in lines:
            if line.lower().startswith('subject:'):
                skip = True
                continue
            if skip and line.strip() == '':
                skip = False
                continue
            result.append(line)
        return '\n'.join(result).strip()
    
    def send_single(self, to_email, subject, body, sender, password, is_html=False, attachment=None):
        try:
            server = smtplib.SMTP("smtp.gmail.com", 587)
            server.starttls()
            server.login(sender, password)
            
            msg = MIMEMultipart()
            msg['From'] = sender
            msg['To'] = to_email
            msg['Subject'] = subject
            
            if is_html:
                msg.attach(MIMEText(body, 'html'))
            else:
                msg.attach(MIMEText(body, 'plain'))
            
            if attachment and os.path.exists(attachment):
                with open(attachment, 'rb') as f:
                    part = MIMEBase('application', 'octet-stream')
                    part.set_payload(f.read())
                    encoders.encode_base64(part)
                    filename = os.path.basename(attachment)
                    part.add_header('Content-Disposition', f'attachment; filename="{filename}"')
                    msg.attach(part)
            
            server.send_message(msg)
            server.quit()
            return True, "Sent"
        except Exception as e:
            return False, str(e)
    
    def save_history(self, email, subject, status):
        history = []
        if os.path.exists(HISTORY_FILE):
            try:
                with open(HISTORY_FILE, 'r') as f:
                    history = json.load(f)
            except:
                history = []
        history.append({
            'email': email,
            'subject': subject,
            'status': status,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        })
        if len(history) > 500:
            history = history[-500:]
        with open(HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=4)
        self.load_history()
    
    def load_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        if not os.path.exists(HISTORY_FILE):
            return
        try:
            with open(HISTORY_FILE, 'r') as f:
                history = json.load(f)
            for entry in history[-50:]:
                self.history_tree.insert("", "end", values=(
                    entry.get('timestamp', '')[:16],
                    entry.get('email', '')[:20],
                    entry.get('status', '')[:10]
                ))
        except:
            pass
    
    def clear_history(self):
        if messagebox.askyesno("Confirm", "Clear all history?"):
            with open(HISTORY_FILE, 'w') as f:
                json.dump([], f)
            self.load_history()
            messagebox.showinfo("Success", "History cleared")
    
    def save_scheduled(self, to_email, subject, body, sender, password, schedule_time, is_html=False, attachment=None):
        scheduled = []
        if os.path.exists(SCHEDULE_FILE):
            try:
                with open(SCHEDULE_FILE, 'r') as f:
                    scheduled = json.load(f)
            except:
                scheduled = []
        scheduled.append({
            'to': to_email,
            'subject': subject,
            'body': body,
            'sender': sender,
            'password': password,
            'schedule_time': schedule_time,
            'is_html': is_html,
            'attachment': attachment,
            'status': 'pending'
        })
        with open(SCHEDULE_FILE, 'w') as f:
            json.dump(scheduled, f, indent=4)
        self.load_scheduled()
    
    def load_scheduled(self):
        for item in self.scheduled_tree.get_children():
            self.scheduled_tree.delete(item)
        if not os.path.exists(SCHEDULE_FILE):
            return
        try:
            with open(SCHEDULE_FILE, 'r') as f:
                scheduled = json.load(f)
            for entry in scheduled:
                if entry.get('status') == 'pending':
                    self.scheduled_tree.insert("", "end", values=(
                        entry.get('schedule_time', '')[:16],
                        entry.get('to', '')[:20],
                        entry.get('status', '')
                    ))
        except:
            pass
    
    def check_scheduled_emails(self):
        def check():
            while True:
                try:
                    if os.path.exists(SCHEDULE_FILE):
                        with open(SCHEDULE_FILE, 'r') as f:
                            scheduled = json.load(f)
                        
                        now = datetime.now().strftime('%Y-%m-%d %H:%M')
                        remaining = []
                        
                        for email in scheduled:
                            if email.get('status') == 'pending' and email.get('schedule_time') <= now:
                                success, msg = self.send_single(
                                    email['to'], email['subject'], email['body'],
                                    email['sender'], email['password'],
                                    email.get('is_html', False),
                                    email.get('attachment')
                                )
                                if success:
                                    self.save_history(email['to'], email['subject'], "Scheduled")
                                email['status'] = 'sent'
                            remaining.append(email)
                        
                        with open(SCHEDULE_FILE, 'w') as f:
                            json.dump(remaining, f, indent=4)
                        self.load_scheduled()
                    
                    time.sleep(60)
                except:
                    time.sleep(60)
        
        thread = threading.Thread(target=check, daemon=True)
        thread.start()
    
    def send_email(self):
        sender = self.sender_entry.get().strip()
        password = self.password_entry.get().strip()
        if not sender or not password:
            messagebox.showwarning("Warning", "Enter Gmail and App Password")
            return
        
        is_html = self.html_toggle.get() == 1
        attachment = self.attachment_path if hasattr(self, 'attachment_path') else None
        
        # Check if scheduled
        if self.schedule_var.get():
            date = self.date_entry.get().strip()
            time_str = self.time_entry.get().strip()
            if not date or not time_str:
                messagebox.showwarning("Warning", "Enter schedule date and time")
                return
            
            schedule_time = f"{date} {time_str}"
            try:
                datetime.strptime(schedule_time, '%Y-%m-%d %H:%M')
            except:
                messagebox.showwarning("Warning", "Invalid date/time. Use YYYY-MM-DD HH:MM")
                return
            
            send_type = self.send_type.get()
            
            if send_type == "Single person":
                to_email = self.recipient_entry.get().strip()
                subject = self.subject_entry.get().strip()
                body = self.message_text.get("1.0", "end").strip()
                
                if not to_email or not subject or not body:
                    messagebox.showwarning("Warning", "Fill all fields")
                    return
                
                self.save_scheduled(to_email, subject, body, sender, password, schedule_time, is_html, attachment)
                messagebox.showinfo("Scheduled", f"Email scheduled for {schedule_time}")
                self.status_label.configure(text=f"Scheduled for {schedule_time}")
                self.clear_form_fields()
                return
            
            else:
                if not self.contacts:
                    messagebox.showwarning("Warning", "Load contacts first")
                    return
                if not self.template:
                    messagebox.showwarning("Warning", "Load template first")
                    return
                
                count = 0
                for contact in self.contacts:
                    personalized = self.personalize(contact)
                    subject = self.get_subject(personalized)
                    body = self.remove_subject(personalized)
                    to_email = contact.get('email', '')
                    
                    if to_email:
                        self.save_scheduled(to_email, subject, body, sender, password, schedule_time, is_html, attachment)
                        count += 1
                
                messagebox.showinfo("Scheduled", f"{count} emails scheduled for {schedule_time}")
                self.status_label.configure(text=f"Scheduled {count} emails")
                self.clear_form_fields()
                return
        
        # Normal send
        send_type = self.send_type.get()
        
        if send_type == "Single person":
            to_email = self.recipient_entry.get().strip()
            subject = self.subject_entry.get().strip()
            body = self.message_text.get("1.0", "end").strip()
            
            if not to_email or not subject or not body:
                messagebox.showwarning("Warning", "Fill all fields")
                return
            if not self.is_valid_email(to_email):
                messagebox.showwarning("Warning", "Invalid email")
                return
            
            self.status_label.configure(text="Sending...")
            self.send_btn.configure(state="disabled")
            self.root.update()
            
            success, msg = self.send_single(to_email, subject, body, sender, password, is_html, attachment)
            
            if success:
                messagebox.showinfo("Success", f"Email sent to {to_email}")
                self.save_history(to_email, subject, "Sent")
                self.status_label.configure(text="Sent")
                self.clear_form_fields()
            else:
                messagebox.showerror("Error", msg)
                self.save_history(to_email, subject, "Failed")
                self.status_label.configure(text="Failed")
            
            self.send_btn.configure(state="normal")
        
        else:
            if not self.contacts:
                messagebox.showwarning("Warning", "Load contacts first")
                return
            if not self.template:
                messagebox.showwarning("Warning", "Load template first")
                return
            if not messagebox.askyesno("Confirm", f"Send to {len(self.contacts)} people?"):
                return
            
            self.status_label.configure(text="Sending...")
            self.send_btn.configure(state="disabled")
            self.progress.set(0)
            self.root.update()
            
            success_count = 0
            fail_count = 0
            total = len(self.contacts)
            
            for i, contact in enumerate(self.contacts):
                personalized = self.personalize(contact)
                subject = self.get_subject(personalized)
                body = self.remove_subject(personalized)
                to_email = contact.get('email', '')
                
                if not to_email:
                    fail_count += 1
                    continue
                
                success, msg = self.send_single(to_email, subject, body, sender, password, is_html, attachment)
                
                if success:
                    success_count += 1
                    self.save_history(to_email, subject, "Sent")
                else:
                    fail_count += 1
                    self.save_history(to_email, subject, "Failed")
                
                self.progress.set((i + 1) / total)
                self.status_label.configure(text=f"{i+1}/{total} | Sent: {success_count}")
                self.root.update()
                time.sleep(1)
            
            messagebox.showinfo("Complete", f"Sent: {success_count}\nFailed: {fail_count}")
            self.status_label.configure(text=f"Sent: {success_count}, Failed: {fail_count}")
            self.progress.set(0)
            self.send_btn.configure(state="normal")
            self.clear_form_fields()

if __name__ == "__main__":
    app = EmailSenderApp()