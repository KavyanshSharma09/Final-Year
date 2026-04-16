from email.mime.text import MIMEText
from email.mime.image import MIMEImage
from email.mime.application import MIMEApplication
from email.mime.multipart import MIMEMultipart
import smtplib
import os
import glob
import datetime
import random
import string

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Email:

    def __init__(self, source):
        self.source = source
        self.location = "Location not recieved yet"
        self.folder_path = os.path.join(_BASE_DIR, "outputs/frame_img/")
        self.files_path = os.path.join(self.folder_path, '*')
        self.files = sorted(glob.iglob(self.files_path), key=os.path.getctime, reverse=True)
        if self.files:
            self.last_file1 = self.files[0]
        else:
            self.last_file1 = None
        self.smtp = smtplib.SMTP('smtp.gmail.com', 587)

    def email_conn(self):
        self.smtp.ehlo()
        self.smtp.starttls()
        self.smtp.login('kavyanshsharma2004@gmail.com', 'wvilmjyevgsglksq')

    def message(self, subject="Python Notification", text="", img=None, attachment=None):
        msg = MIMEMultipart()
        msg['Subject'] = subject
        msg.attach(MIMEText(text))

        if img is not None:
            if type(img) is not list:
                img = [img]
            for one_img in img:
                img_data = open(one_img, 'rb').read()
                msg.attach(MIMEImage(img_data, name=os.path.basename(one_img)))

        if attachment is not None:
            if type(attachment) is not list:
                attachment = [attachment]

            for one_attachment in attachment:
                with open(one_attachment, 'rb') as f:
                    file = MIMEApplication(f.read(), name=os.path.basename(one_attachment))
                file['Content-Disposition'] = f'attachment;\n\t\t\tfilename="{os.path.basename(one_attachment)}"'
                msg.attach(file)

        return msg

    def send_email(self, send_message, location, mail, vcd_reference_code):
        current_date = datetime.date.today()
        current_time = datetime.datetime.now().time()
        msg = self.message(
            " Attention !, Vehicle Crash Detected !",
            send_message
            + "\nVehicle Crash Detection Reference Number : " + vcd_reference_code
            + "\nDate : " + str(current_date)
            + "\nTime : " + str(current_time)
            + "\nLocation :" + location
            + "\nNOTE : This is an Automatically Generated Mail ,Please do not reply to it"
            + "\nThank you for your cooperation in this matter."
            + "\nSincerely,"
            + "\nRoad Safety Department",
            self.last_file1
        )
        to = [mail]
        self.smtp.sendmail(
            from_addr="kavyanshsharma2004@gmail.com",
            to_addrs=to,
            msg=msg.as_string()
        )
        print("Email Alert Successfully Sent")

    def quit_conn(self):
        self.smtp.quit()

    def run_mail(self):
        try:
            rto_message = open(os.path.join(_BASE_DIR, 'messages/rto_message.txt')).read().strip()
            hospital_message = open(os.path.join(_BASE_DIR, 'messages/hospital_message.txt')).read().strip()
            police_message = open(os.path.join(_BASE_DIR, 'messages/police_message.txt')).read().strip()
            code_length = 6
            vcd_reference_code = "VCD" + ''.join(random.choices(string.ascii_uppercase + string.digits, k=code_length))

            if self.source == 0:
                self.location = "ABC Street,Inner Circle,Bengaluru"
            else:
                self.location = "BE Road ,XYZ LAYOUT,Bengaluru"

            print(self.location)
            self.email_conn()
            self.send_email(hospital_message, self.location, "kavyanshsharma2004@gmail.com", vcd_reference_code)
            self.send_email(police_message, self.location, "kavyanshsharma2004@gmail.com", vcd_reference_code)
            self.send_email(rto_message, self.location, "kavyanshsharma2004@gmail.com", vcd_reference_code)
            self.quit_conn()
        except Exception as e:
            print(f"Failed to send email alert: {e}")
