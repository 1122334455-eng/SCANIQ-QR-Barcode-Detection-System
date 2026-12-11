# SCANIQ – Intelligent QR & Barcode Detection System

<p align="center">
  <strong>A Computer Vision-Based QR Code & Barcode Scanning Platform</strong>
</p>

<p align="center">
  Python • OpenCV • ZXing-C++ • Flask • React • Vite
</p>

---

## About the Project

**SCANIQ** is an intelligent QR code and barcode detection system built using Python, Computer Vision, and modern web technologies.

It combines a Python-based detection engine with a Flask REST API and a React-powered dashboard to provide image-based scanning, live camera scanning, detection history, and analytics.

The system is designed to detect and decode multiple QR codes and barcode formats efficiently.

## Key Features

- QR Code Detection and Decoding
- Barcode Detection and Decoding
- Multi-Code Detection
- Image Upload and Scanning
- Real-Time Camera Scanning
- OpenCV and ZXing-C++ Integration
- Duplicate Detection Prevention
- Audio Detection Alerts
- CSV-Based Scan History
- Interactive React Dashboard
- Scan Analytics
- CSV, Excel, and PDF Export

## Technology Stack

| Category | Technologies |
|---|---|
| Programming Language | Python, JavaScript |
| Computer Vision | OpenCV |
| Barcode Engine | ZXing-C++ |
| Backend | Flask |
| Frontend | React, Vite |
| UI & Animation | CSS, Framer Motion, Lucide React |
| Data Export | CSV, OpenPyXL, ReportLab |

## Project Architecture

```text
SCANIQ/
│
├── src/
│   ├── qr/
│   ├── barcode/
│   └── utils/
│
├── frontend/
│   ├── public/
│   └── src/
│
├── dataset/
├── tests/
├── output/
│
├── backend_api.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation Guide

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/SCANIQ-QR-Barcode-Detection-System.git
cd SCANIQ-QR-Barcode-Detection-System
```

### 2. Create Virtual Environment

```bash
python -m venv venv
```

Activate on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start Python Backend

```bash
python backend_api.py
```

Backend:

```text
http://127.0.0.1:5000
```

### 5. Install Frontend Dependencies

Open another terminal:

```bash
cd frontend
npm install
```

### 6. Run React Dashboard

```bash
npm run dev
```

Open the local URL provided by Vite, usually:

```text
http://localhost:5173
```

## API Endpoints

| Endpoint | Function |
|---|---|
| `/api/health` | Backend health check |
| `/api/scan/image` | Image scanning |
| `/api/scan/live` | Live camera scanning |
| `/api/history` | Detection history |
| `/api/analytics` | Scan analytics |
| `/api/export/csv` | CSV export |
| `/api/export/excel` | Excel export |
| `/api/export/pdf` | PDF export |

## Detection Workflow

1. Capture or upload an image.
2. Send the image to the Flask backend.
3. Process it using OpenCV and ZXing-C++.
4. Detect and decode QR codes and barcodes.
5. Display results in the React dashboard.
6. Store scan events in detection history.
7. Review analytics and export records.

## Project Category

Artificial Intelligence | Computer Vision | Image Processing | Full-Stack Development

## Future Improvements

- Enhanced multi-code recognition.
- Improved real-time scanning performance.
- Additional barcode format support.
- Advanced analytics and reporting.
- Production deployment.

## Author

**Sharif Ullah**

GitHub: https://github.com/1122334455-eng

LinkedIn: https://linkedin.com/in/sharif-khan016564327

## License

A formal open-source license will be added when selected by the project owner.
