# Vehicle Crash Detector

Vehicle Crash Detector is an automated deep-learning-based software system designed to monitor live or pre-recorded video feeds for vehicle accidents. When a crash is detected, the system immediately captures evidence (images and video) and alerts designated authorities—such as Hospitals, Police Stations, and the Regional Transport Office (RTO)—via email and SMS.

## Features

- **Real-Time & Offline Detection**: Process both live-camera feeds and pre-recorded video files.
- **High Accuracy AI Model**: Utilizes TensorFlow and the Object Detection API to accurately identify vehicle collisions. 
- **Automated Alerting System**:
  - **Email Alerts**: Automatically sends emails containing incident details and a captured image of the crash frame to predefined emergency contacts via `smtplib`.
   - **SMS Alerts**: Sends immediate SMS warnings securely via the **Twilio API**, complete with precise location details.
- **Media Archiving**: Captures the exact frame of the crash, generates a sharpened zoomed-in label image, and records a video snippet of the detection, storing them in the `outputs/` directory.
- **Crash History & Records**: Maintains an `accident_history.jsonl` log of all detections with their respective alert statuses.
- **Built-in Record Viewer**: A dedicated UI component (`image_data_viewer.py`) built with Tkinter ensures that previously recorded events can be easily reviewed without leaving the application.

## Architecture & Tech Stack

This project is built using Python, with a modular architecture broken down into the following distinct functional components:

1. **User Interface (UI)**:
   - Built with **Tkinter**.
   - `vcd_ui.py` sets up the main dashboard with options to choose the video source, monitor the detection status, and navigate to the records screen.
   
2. **Detection Engine**:
   - Built with **TensorFlow 2**, **OpenCV**, and the **Object Detection API**.
   - `vehicle_crash_detection.py` handles the core processing loop: loading the exported TensorFlow `saved_model` and `label_map.pbtxt`, running inference frame by frame, rendering bounding boxes, maintaining an inference score threshold (0.50), and counting positive detections to mitigate false positives before triggering the alert system.
   
3. **Alerting System**:
   - `email_alert.py`: Constructs multipart MIME messages using captured frames and sends emails using `smtplib` over port 587.
   - `sms_alert.py`: Uses the Twilio Python SDK to send SMS alerts. It utilizes environment variables for robust and secure handling of credentials and recipient phone numbers.

4. **Storage & Logging**:
   - Outputs are safely grouped within standard directories (`outputs/frame_img`, `outputs/detection_video`, `outputs/inside_label_img`).
   - Logging is handled locally through structured JSON lines format, offering a persistent, easily parseable detection history.

## Prerequisites

- Python 3.8+
- [Git](https://git-scm.com/)

Dependencies required (from `requirements.txt`):
- `tensorflow>=2.10.0`
- `opencv-python>=4.6.0`
- `numpy>=1.23.0`
- `Pillow>=9.0.0`
- `matplotlib>=3.5.0`
- `requests>=2.28.0`
- `twilio>=9.0.0`
- `protobuf>=3.20.0`

## Installation

1. **Clone the repository:**

   ```bash
   git clone https://github.com/your-username/vehicle-crash-detector.git
   cd vehicle-crash-detector/vehicle-crash-detector-main
   ```

2. **Install the dependencies:**

   It is recommended to run this inside a virtual environment.

   ```bash
   pip install -r requirements.txt
   ```

3. **Configure SMS Credentials:**

   To enable SMS alerts, configure Twilio environment variables.
   
   **For Windows (Command Prompt):**
   ```cmd
   set TWILIO_ACCOUNT_SID=your_account_sid
   set TWILIO_AUTH_TOKEN=your_auth_token
   set TWILIO_FROM_NUMBER=+1415XXXXXXX
   set TWILIO_TO_NUMBERS=+918791305351
   ```

   **For Linux/macOS:**
   ```bash
   export TWILIO_ACCOUNT_SID="your_account_sid"
   export TWILIO_AUTH_TOKEN="your_auth_token"
   export TWILIO_FROM_NUMBER="+1415XXXXXXX"
   export TWILIO_TO_NUMBERS="+918791305351"
   ```

## Usage

1. To launch the Application GUI, navigate to the `vehicle-crash-detector-main` folder and run the `main.py` file:

   ```bash
   cd vehicle-crash-detector-main
   python main.py
   ```

2. Select a Video Source from the dropdown menu (either **Video File** or **Live-Camera**).
3. If "Video File" is selected, a file dialog will appear to choose standard video formats (e.g., .mp4).
4. Click on **Detection OFF** to toggle it to **Detection ON**.
5. The model will initialize. Watch the live inference in the main view!
6. If a vehicle crash is recorded persistently, the system will save the outputs, update the JSONL history ledger, and dispatch SMS/Email notifications immediately. 
7. Use the **Records** button in the sidebar to view historical logs and frames of previous alerts.

## Project Structure

```
vehicle-crash-detector-main/
├── main.py                          # Entry point of the application
├── vcd_ui.py                        # Tkinter User Interface definition
├── vehicle_crash_detection.py       # Core inference and detection script
├── email_alert.py                   # Mail alert generation & management
├── sms_alert.py                     # Twilio SMS request logic
├── image_data_viewer.py             # UI to read the JSONL history and display images
├── requirements.txt                 # Project packages dependencies
├── label_map.pbtxt                  # Protobuf configuration containing detection classes
├── messages/                        # Texts dynamically read to construct email templates
├── outputs/                         # Storage directory for crash footage, frames, labels, and JSONL log
├── inference_graph/                 # Pre-trained TF saved model folder
└── resources/                       # Static app resources (Icons, images)
```

## Disclaimer

This software is for educational/reference purposes and may require further optimization regarding inference speed per frame or object detection stability for a full-scale physical production environment. Ensure proper ethical considerations regarding data, privacy, and video surveillance in your specific deployment region. Always thoroughly test before deploying in real-world scenarios.
