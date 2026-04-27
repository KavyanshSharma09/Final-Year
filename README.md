# Vehicle Crash Detector

Vehicle Crash Detector is a desktop application that detects vehicle crash events from live camera or video files. On detection, it saves evidence (frame, cropped label image, detection video), writes a JSONL history record, and triggers email/SMS alerts.

## Features

- Real-time and offline detection (webcam and video file input)
- TensorFlow SavedModel inference with Object Detection API utilities
- Automatic incident archiving in the `outputs` directory
- Alert pipeline with:
  - email notifications via SMTP (Gmail App Password)
  - SMS notifications via Twilio
- Built-in records viewer to inspect incident history and generated images

## Tech Stack

- Python + Tkinter desktop UI
- TensorFlow 2 and TensorFlow Object Detection API modules (included in repo)
- OpenCV and Pillow for image/video processing
- Twilio SDK for SMS alerts

## Repository Layout

This repository has two levels:

- Root folder: `vehicle-crash-detector-main/`
- App folder: `vehicle-crash-detector-main/vehicle-crash-detector-main/`

The runnable application entry point is inside the inner folder.

## Prerequisites

- Python 3.10 or 3.11 recommended (TensorFlow compatibility)
- pip

## Installation

1. Create and activate a virtual environment (recommended).

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Install dependencies from the repository root:

```bash
pip install -r requirements.txt
```

## Alert Configuration

### Email (required for email alerts)

Set Gmail App Password:

Windows PowerShell:

```powershell
$env:VCD_EMAIL_APP_PASSWORD="your_gmail_app_password"
```

Notes:

- Current sender/recipient addresses are defined in `email_alert.py` via the `ALERT_EMAIL` constant.
- The app password is normalized automatically if pasted with spaces.

### SMS via Twilio (required for SMS alerts)

Minimum required:

Windows PowerShell:

```powershell
$env:TWILIO_ACCOUNT_SID="ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
$env:TWILIO_AUTH_TOKEN="your_auth_token"
$env:TWILIO_TO_NUMBERS="+911234567890,+919876543210"
```

Choose one sender option:

```powershell
$env:TWILIO_FROM_NUMBER="+1415XXXXXXX"
# or
$env:TWILIO_MESSAGING_SERVICE_SID="MGxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

Optional:

```powershell
$env:TWILIO_DEFAULT_COUNTRY_CODE="+91"
$env:TWILIO_SMS_MODE="trial-safe"   # use "full" for full message body
```

## Run the Application

From repository root:

```bash
cd vehicle-crash-detector-main
python main.py
```

## Outputs

Generated files are written to:

- `vehicle-crash-detector-main/outputs/frame_img`
- `vehicle-crash-detector-main/outputs/inside_label_img`
- `vehicle-crash-detector-main/outputs/detection_video`
- `vehicle-crash-detector-main/outputs/accident_history.jsonl`

## Troubleshooting

- If email fails with SMTP 535, verify Gmail 2-Step Verification and App Password.
- If SMS is skipped, verify Twilio environment variables are set in the same shell session where the app is launched.
- If model load fails, verify the SavedModel exists in `vehicle-crash-detector-main/inference_graph/saved_model`.

## Disclaimer

This project is intended for academic and prototype usage. Validate model performance, alerting reliability, and legal/privacy requirements before real-world deployment.
