import os
import re
try:
    import winreg
except ImportError:  # Non-Windows platforms do not provide winreg.
    winreg = None

from twilio.base.exceptions import TwilioRestException
from twilio.rest import Client


class Sms:
    @staticmethod
    def _read_windows_env_var(var_name):
        if winreg is None:
            return ""

        key_locations = [
            (winreg.HKEY_CURRENT_USER, r"Environment"),
            (
                winreg.HKEY_LOCAL_MACHINE,
                r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment",
            ),
        ]
        for hive, subkey in key_locations:
            try:
                with winreg.OpenKey(hive, subkey) as key:
                    value, _ = winreg.QueryValueEx(key, var_name)
                    if value:
                        return str(value)
            except OSError:
                continue
        return ""

    @classmethod
    def _get_env_value(cls, var_name, default=""):
        value = os.getenv(var_name)
        if value is not None and str(value).strip() != "":
            return str(value)

        fallback = cls._read_windows_env_var(var_name)
        if fallback:
            return fallback

        return default

    def __init__(self, source):
        self.source = source
        self.message = "This is a Message send from Vehicle Crash Detector System , An accident involving a Vehicle Crash was detected from the CCTV Footage,detailed information" \
                       " including location and image of the incident is send as the mail for reference," \
                       " Please Send the Required Forces to the Location immediately."
        self.location = "Location not received yet"
        self.default_country_code = self._normalize_country_code(
            self._get_env_value("TWILIO_DEFAULT_COUNTRY_CODE", "+91")
        )
        self.account_sid = self._get_env_value("TWILIO_ACCOUNT_SID", "").strip()
        self.auth_token = self._get_env_value("TWILIO_AUTH_TOKEN", "").strip()
        self.from_number = self._to_e164(self._get_env_value("TWILIO_FROM_NUMBER", "").strip())
        self.messaging_service_sid = self._get_env_value("TWILIO_MESSAGING_SERVICE_SID", "").strip()

        # Keep FAST2SMS_NUMBERS as fallback input to avoid breaking older setups.
        raw_numbers = self._get_env_value("TWILIO_TO_NUMBERS", "").strip() or self._get_env_value("FAST2SMS_NUMBERS", "").strip()
        self.numbers = self._normalize_numbers(raw_numbers)

    @staticmethod
    def _normalize_country_code(raw_country_code):
        digits = "".join(ch for ch in str(raw_country_code) if ch.isdigit())
        if not digits:
            return "+91"
        return f"+{digits}"

    def _to_e164(self, raw_number):
        value = str(raw_number).strip()
        if not value:
            return ""

        if value.startswith("+"):
            digits = "".join(ch for ch in value if ch.isdigit())
            return f"+{digits}" if digits else ""

        digits = "".join(ch for ch in value if ch.isdigit())
        if not digits:
            return ""

        if digits.startswith("00") and len(digits) > 2:
            return f"+{digits[2:]}"

        if len(digits) == 10:
            return f"{self.default_country_code}{digits}"

        if 11 <= len(digits) <= 15:
            return f"+{digits}"

        return ""

    def _normalize_numbers(self, raw_numbers):
        parts = re.split(r"[,;\n]+", str(raw_numbers).strip())
        seen = set()
        normalized = []
        for part in parts:
            if not part:
                continue
            formatted = self._to_e164(part)
            if formatted and formatted not in seen:
                seen.add(formatted)
                normalized.append(formatted)
        return normalized

    def send_sms(self):
        if self.source == 0:
            self.location = "ABC Street,Inner Circle,Bengaluru"
        else:
            self.location = "BE Road ,XYZ LAYOUT,Bengaluru"
        verbose_message_text = (
            self.message
            + "\n Location Received :"
            + self.location
            + "\nThis is an automatically generated SMS - please do not reply to it."
            + " For any queries regarding the same, please contact the Road Safety Department"
        )
        concise_message_text = (
            "ALERT: Vehicle crash detected. "
            f"Location: {self.location}. "
            "Dispatch emergency response."
        )
        sms_mode = self._get_env_value("TWILIO_SMS_MODE", "trial-safe").strip().lower()
        message_text = concise_message_text if sms_mode != "full" else verbose_message_text

        if not self.account_sid or not self.auth_token:
            print("TWILIO_ACCOUNT_SID or TWILIO_AUTH_TOKEN is not configured; SMS alert skipped")
            return False, "SMS skipped: missing TWILIO_ACCOUNT_SID or TWILIO_AUTH_TOKEN"

        if not self.numbers:
            print("TWILIO_TO_NUMBERS is not configured; SMS alert skipped")
            return False, "SMS skipped: missing TWILIO_TO_NUMBERS"

        if not self.messaging_service_sid and not self.from_number:
            print("TWILIO_FROM_NUMBER or TWILIO_MESSAGING_SERVICE_SID is not configured; SMS alert skipped")
            return False, "SMS skipped: missing TWILIO_FROM_NUMBER or TWILIO_MESSAGING_SERVICE_SID"

        try:
            client = Client(self.account_sid, self.auth_token)
        except Exception as exc:
            print(f"Unable to initialize Twilio client: {exc}")
            return False, f"SMS client init failed: {exc}"

        failed_messages = []
        sent_count = 0
        for number in self.numbers:
            payload = {
                "body": message_text,
                "to": number,
            }
            if self.messaging_service_sid:
                payload["messaging_service_sid"] = self.messaging_service_sid
            else:
                payload["from_"] = self.from_number

            try:
                response = client.messages.create(**payload)
                sent_count += 1
                print(f"SMS sent to {number}. SID: {response.sid}")
            except TwilioRestException as exc:
                # Twilio trial accounts may reject long multi-segment SMS with error 30044.
                if getattr(exc, "code", None) == 30044:
                    retry_payload = dict(payload)
                    retry_payload["body"] = concise_message_text
                    try:
                        response = client.messages.create(**retry_payload)
                        sent_count += 1
                        print(f"SMS sent to {number} with concise trial-safe body. SID: {response.sid}")
                        continue
                    except TwilioRestException as retry_exc:
                        failed_messages.append(f"{number}: {retry_exc.msg}")
                    except Exception as retry_exc:
                        failed_messages.append(f"{number}: {retry_exc}")
                else:
                    failed_messages.append(f"{number}: {exc.msg}")
            except Exception as exc:
                failed_messages.append(f"{number}: {exc}")

        if failed_messages:
            detail = failed_messages[0]
            if sent_count > 0:
                print(f"SMS partially sent via Twilio. Successful: {sent_count}, Failed: {len(failed_messages)}")
                return False, f"SMS partially failed: {detail}"
            print(f"SMS failed via Twilio: {detail}")
            return False, f"SMS failed: {detail}"

        print("SMS Alert Successfully Sent via Twilio")
        return True, f"SMS alert sent to {sent_count} recipient(s)"

    def run_sms(self):
        return self.send_sms()
