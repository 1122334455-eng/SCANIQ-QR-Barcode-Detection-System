# SCANIQ – Intelligent QR & Barcode Detection System

A hybrid Python and React-based application for detecting, decoding, and managing QR codes and barcodes through image uploads and live camera scanning.

## Overview

SCANIQ is an intelligent scanning system that combines computer vision, multi-format barcode detection, a Python Flask backend, and a modern React dashboard.

The system supports image-based scanning and real-time camera scanning, with detection history and analytics.

## Key Features

- QR Code Detection and Decoding
- Barcode Detection and Decoding
- Multi-Code Detection
- Image Upload and Scanning
- Live Camera Scanning
- OpenCV and ZXing-C++ Integration
- Duplicate Detection Prevention
- Audio Alerts
- CSV-Based Detection History
- Scan History and Analytics Dashboard
- CSV, Excel, and PDF Export Support

## Technology Stack

### Backend
- Python
- Flask
- OpenCV
- ZXing-C++
- Pandas
- NumPy

### Frontend
- React
- Vite
- JavaScript
- CSS
- Framer Motion
- Lucide React

### Data Management
- CSV
- OpenPyXL
- ReportLab

## Project Structure

```text
SCANIQ-QR-Barcode-Detection-System/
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
├── dashboard/
├── output/
│
├── backend_api.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/YOUR_USERNAME/SCANIQ-QR-Barcode-Detection-System.git
cd SCANIQ-QR-Barcode-Detection-System
```

### 2. Create a Python Virtual Environment

```bash
python -m venv venv
```

Activate it on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the Python Backend

```bash
python backend_api.py
```

Backend address:

```text
http://127.0.0.1:5000
```

### 5. Install Frontend Dependencies

Open another terminal:

```bash
cd frontend
npm install
```

### 6. Start the React Dashboard

```bash
npm run dev
```

Open the Vite development URL shown in your terminal, usually:

```text
http://localhost:5173
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `/api/health` | Backend health status |
| `/api/scan/image` | Scan uploaded images |
| `/api/scan/live` | Process live camera frames |
| `/api/history` | Retrieve scan history |
| `/api/analytics` | Retrieve scan analytics |
| `/api/export/csv` | Export scan history as CSV |
| `/api/export/excel` | Export scan history as Excel |
| `/api/export/pdf` | Export scan history as PDF |

## Detection Workflow

1. Capture an image or camera frame.
2. Send the image to the Python backend.
3. Process the image using OpenCV and ZXing-C++.
4. Detect and decode QR codes and barcodes.
5. Display detection results in the React dashboard.
6. Save scan events in detection history.
7. View analytics and export scan records.

## Project Information

**Project Name:** SCANIQ – Intelligent QR & Barcode Detection System

**Category:** Artificial Intelligence / Computer Vision

**Backend:** Python and Flask

**Frontend:** React and Vite

## Future Improvements

- Enhanced multi-code detection.
- Improved real-time scanning performance.
- Additional barcode format support.
- Advanced detection analytics.
- Production deployment.

## License

This project is available for educational and research purposes. A formal license can be added when the project owner selects one.
