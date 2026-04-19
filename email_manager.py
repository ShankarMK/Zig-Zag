import imaplib
import email
from email.header import decode_header
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import time

class EmailManager:
    def __init__(self):
        self.EMAIL_ACCOUNT = "zigzag.admin.my@gmail.com" 
        self.APP_PASSWORD = "woalbxcssfgnqaqm" # App password check pannikonga
        self.IMAP_SERVER = "imap.gmail.com"
        self.SMTP_SERVER = "smtp.gmail.com"
        self.SMTP_PORT = 465

    def _connect(self):
        mail = imaplib.IMAP4_SSL(self.IMAP_SERVER)
        mail.login(self.EMAIL_ACCOUNT, self.APP_PASSWORD)
        return mail

    def fetch_inbox_emails(self, limit=7):
        emails_list = []
        try:
            mail = self._connect()
            mail.select("inbox")
            status, unread_data = mail.search(None, "UNSEEN")
            unread_ids = unread_data[0].split()
            status, messages = mail.search(None, "ALL")
            email_ids = messages[0].split()
            latest_email_ids = email_ids[-limit:]
            latest_email_ids.reverse() 

            for e_id in latest_email_ids:
                status, msg_data = mail.fetch(e_id, "(BODY.PEEK[])") 
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        subject, encoding = decode_header(msg["Subject"])[0]
                        if isinstance(subject, bytes):
                            subject = subject.decode(encoding if encoding else "utf-8", errors="ignore")
                        sender = msg.get("From")
                        date_str = msg.get("Date")
                        is_unread = e_id in unread_ids
                        emails_list.append({
                            "id": e_id.decode('utf-8'),
                            "sender": sender,
                            "subject": subject,
                            "date": date_str,
                            "is_unread": is_unread
                        })
            mail.logout()
            return emails_list
        except Exception as e:
            print(f"Error fetching inbox: {e}")
            return []

    # 🌟 NEW: Sent folder emails-ai Gmail-lerunthu edukka
    def fetch_sent_emails(self, limit=7):
        emails_list = []
        try:
            mail = self._connect()
            # Gmail-la sent folder peyar oru oru neram maarum, ithu safe method
            sent_folder = '"[Gmail]/Sent Mail"'
            mail.select(sent_folder)
            status, messages = mail.search(None, "ALL")
            email_ids = messages[0].split()
            latest_ids = email_ids[-limit:]
            latest_ids.reverse()

            for e_id in latest_ids:
                status, msg_data = mail.fetch(e_id, "(BODY.PEEK[])")
                for response_part in msg_data:
                    if isinstance(response_part, tuple):
                        msg = email.message_from_bytes(response_part[1])
                        subject, encoding = decode_header(msg["Subject"])[0]
                        if isinstance(subject, bytes):
                            subject = subject.decode(encoding if encoding else "utf-8", errors="ignore")
                        emails_list.append({
                            "id": e_id.decode('utf-8'),
                            "sender": f"To: {msg.get('To')}",
                            "subject": subject,
                            "date": msg.get("Date"),
                            "is_unread": False
                        })
            mail.logout()
            return emails_list
        except Exception:
            return []

    def mark_as_read(self, email_id):
        try:
            mail = self._connect()
            mail.select("inbox")
            mail.store(email_id, '+FLAGS', '\\Seen')
            mail.logout()
        except: pass

    def soft_delete_email(self, email_id):
        try:
            mail = self._connect()
            mail.select("inbox")
            mail.store(email_id, '+FLAGS', '\\Deleted')
            mail.expunge()
            mail.logout()
        except: pass

    def delete_forever(self):
        try:
            mail = self._connect()
            try: mail.select('"[Gmail]/Trash"')
            except: mail.select('"[Gmail]/Bin"')
            status, messages = mail.search(None, "ALL")
            for e_id in messages[0].split():
                mail.store(e_id, '+FLAGS', '\\Deleted')
            mail.expunge()
            mail.logout()
        except: pass

    def send_email(self, to_address, subject, body):
        try:
            msg = MIMEMultipart()
            msg['From'] = self.EMAIL_ACCOUNT
            msg['To'] = to_address
            msg['Subject'] = subject
            msg.attach(MIMEText(body, 'plain'))
            with smtplib.SMTP_SSL(self.SMTP_SERVER, self.SMTP_PORT) as server:
                server.login(self.EMAIL_ACCOUNT, self.APP_PASSWORD)
                server.send_message(msg)
            self._append_to_sent(msg)
            return True
        except: return False

    def _append_to_sent(self, msg):
        try:
            mail = self._connect()
            mail.append('"[Gmail]/Sent Mail"', '\\Seen', imaplib.Time2Internaldate(time.time()), msg.as_bytes())
            mail.logout()
        except: pass