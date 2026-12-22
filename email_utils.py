import smtplib
from email.mime.text import MIMEText

def send_email(to_email, message):
    sender = "manaswinikamarapu@gmail.com"
    password = "hayfrpusjbqhrgyu"

    msg = MIMEText(message, "html")
    msg["Subject"] = "Response from Hospitality AI"
    msg["From"] = sender
    msg["To"] = to_email

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login(sender, password)
    server.send_message(msg)
    server.quit()