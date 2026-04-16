import os
import requests
class Sms:
    def __init__(self, source):
        self.source = source
        self.message = "This is a Message send from Vehicle Crash Detector System , An accident involving a Vehicle Crash was detected from the CCTV Footage,detailed information" \
                       " including location and image of the incident is send as the mail for reference," \
                       " Please Send the Required Forces to the Location immediately."
        self.location = "Location not received yet"
        self.api_key = os.getenv("FAST2SMS_API_KEY", "").strip()
        self.numbers = os.getenv("FAST2SMS_NUMBERS", "").strip()
    def send_sms(self):
        url = "https://www.fast2sms.com/dev/bulkV2"
        if self.source == 0:
            self.location = "ABC Street,Inner Circle,Bengaluru"
        else:
            self.location = "BE Road ,XYZ LAYOUT,Bengaluru"
        message_text = (
            self.message
            + "\n Location Received :"
            + self.location
            + "\nThis is an automatically generated SMS - please do not reply to it."
            + " For any queries regarding the same, please contact the Road Safety Department"
        )
        if not self.api_key or not self.numbers:
            print("FAST2SMS_API_KEY or FAST2SMS_NUMBERS is not configured; SMS alert skipped")
            return False, "SMS skipped: missing FAST2SMS_API_KEY or FAST2SMS_NUMBERS"
        querystring = {
            "authorization": self.api_key,
            "message": message_text,
            "language": "english",
            "route": "q",
            "numbers": self.numbers,
        }
        headers = {'cache-control': "no-cache"}
        try:
            response = requests.get(url, headers=headers, params=querystring, timeout=15)
            response.raise_for_status()
            try:
                payload = response.json()
            except ValueError:
                payload = {}
            if payload.get("return") is True:
                print("SMS Alert Successfully Sent")
                return True, "SMS alert sent"
            error_message = payload.get("message", "Unknown Fast2SMS error")
            print(f"SMS alert failed: {error_message}")
            return False, f"SMS failed: {error_message}"
        except requests.RequestException as exc:
            print(f"Oops! Something wrong while trying to send SMS Alert: {exc}")
            return False, f"SMS request failed: {exc}"
    def run_sms(self):
        return self.send_sms()
