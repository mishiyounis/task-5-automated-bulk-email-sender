                                             :Bulk Email Sender:

- What is this project?

This is a professional bulk email sending application built with Python and CustomTkinter. It has a modern Windows 11 style graphical interface that allows users to send personalized emails to single recipients or multiple contacts at once. The system is designed for email marketing campaigns and automated notifications. It supports loading contacts from CSV files, using email templates with placeholders, attaching files, scheduling emails for future delivery, and maintaining a complete history of all sent emails. The application uses Gmail's SMTP server with secure app password authentication.

- Key Features:

The application allows users to send single emails by manually entering recipient, subject, and message. For bulk emails, users can load a CSV file containing names, emails, and companies, and the system sends personalized emails to each contact automatically. The template system supports placeholders like {name}, {Name}, {NAME}, {company}, {Company}, {COMPANY}, and {email} which are replaced with actual contact data when sending. For example, a template saying "Dear {name}, welcome to {company}" becomes "Dear Ali Khan, welcome to ABC Corp" for that specific contact.

- Advanced Features:

The application includes three bonus features. First, file attachments allow users to send PDFs, images, or any other file along with emails. Second, HTML mode enables users to create professional styled emails with colors, bold text, and links. Third, the schedule send feature lets users select a future date and time for email delivery. A background thread checks every minute and sends emails automatically when the scheduled time arrives. All sent emails are recorded in a history file showing recipient, subject, status, and timestamp.

- How to Set Up:

Before running the application, you need to install CustomTkinter using the command "pip install customtkinter". You also need a Gmail account with 2-Step Verification enabled. Generate a 16-digit App Password from your Google Account settings under Security → App Passwords. This app password is required because regular Gmail passwords do not work with third-party applications.

- How to Use:

First, create a contacts.csv file with three columns: name, email, and company. Each row represents one contact. Second, create a template.txt file where the first line starts with "Subject:" followed by the email subject, and the remaining lines contain the message with placeholders like {name} and {company}. Run the application using "python email_sender.py". Enter your Gmail and app password in the left panel. Load your contacts from the Contacts tab and load your template from the Template tab. Select "Multiple people" from the Send to dropdown and click Send Email. The system will send personalized emails to all contacts while showing progress in the progress bar.

- For Single Emails:

Select "Single person" from the Send to dropdown. Enter the recipient's email address, subject, and message manually. You can also attach files or enable HTML mode if needed. Click Send Email to send immediately or enable Schedule send to choose a future delivery time.

- Placeholders Reference

The following placeholders work in templates: {name} inserts the contact's name, {Name} inserts name with capital first letter, {NAME} inserts name in all caps, {company} inserts company name, {Company} inserts company with capital first letter, {COMPANY} inserts company in all caps, and {email} inserts the email address.

- File Structure

The application creates several files automatically. The contacts.csv file contains your contact list. The template.txt file contains your email template. The email_history.json file stores records of all sent emails. The scheduled_emails.json file stores emails waiting to be sent at scheduled times. Do not delete these JSON files if you want to preserve your history.

- Troubleshooting

If you get an authentication error, make sure you are using the 16-digit app password, not your regular Gmail password. If emails are not sending, check your internet connection. If schedule send is not working, keep the application running as it only works while the program is active. If the template is not applying, ensure the first line of your template file starts with "Subject:".
