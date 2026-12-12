
import { useState, useEffect, useRef, useCallback } from "react";
import {
  Camera,
  CameraOff,
  ScanLine,
  ShieldCheck,
  AlertCircle,
  RefreshCw,
} from "lucide-react";

import "./LiveScanner.css";

const API_URL = "http://127.0.0.1:5000/api/scan/live";

export default function LiveScanner() {
  const videoRef = useRef(null);
  const canvasRef = useRef(null);
  const streamRef = useRef(null);
  const busyRef = useRef(false);

  const [running, setRunning] = useState(false);
  const [detections, setDetections] = useState([]);
  const [error, setError] = useState("");
  const [cameraLoading, setCameraLoading] = useState(false);
  const [totalDetected, setTotalDetected] = useState(0);
  const [status, setStatus] = useState("Camera stopped");

  // Start webcam
  const startCamera = async () => {
    try {
      setError("");
      setCameraLoading(true);
      setStatus("Connecting to webcam...");

      if (!navigator.mediaDevices?.getUserMedia) {
        throw new Error(
          "Camera API unavailable. Please use localhost or HTTPS."
        );
      }

      const stream = await navigator.mediaDevices.getUserMedia({
        video: {
          width: { ideal: 1280 },
          height: { ideal: 720 },
        },
        audio: false,
      });

      streamRef.current = stream;

      const video = videoRef.current;

      if (!video) {
        throw new Error("Video element is not available.");
      }

      video.srcObject = stream;
      video.muted = true;
      video.playsInline = true;

      await video.play();

      setRunning(true);
      setStatus("Live scanner active");
      setError("");
    } catch (err) {
      console.error("Camera initialization error:", err);

      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
      }

      if (videoRef.current) {
        videoRef.current.srcObject = null;
      }

      setRunning(false);

      const messages = {
        NotAllowedError:
          "Camera permission denied. Allow camera access in Chrome.",
        NotFoundError:
          "No webcam found. Check your laptop camera.",
        NotReadableError:
          "Camera is busy. Close other applications using the webcam.",
        OverconstrainedError:
          "Camera does not support the requested settings.",
        AbortError:
          "Camera startup was interrupted. Please try again.",
      };

      setError(
        messages[err.name] ||
        err.message ||
        "Unable to initialize webcam."
      );

      setStatus("Camera unavailable");
    } finally {
      setCameraLoading(false);
    }
  };

  // Stop webcam
  const stopCamera = useCallback(() => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((track) => track.stop());
      streamRef.current = null;
    }

    if (videoRef.current) {
      videoRef.current.pause();
      videoRef.current.srcObject = null;
    }

    busyRef.current = false;

    setRunning(false);
    setDetections([]);
    setTotalDetected(0);
    setError("");
    setStatus("Camera stopped");
  }, []);

  // Capture frame and send to Flask
  const scanFrame = useCallback(async () => {
    const video = videoRef.current;
    const canvas = canvasRef.current;

    if (
      !video ||
      !canvas ||
      video.readyState < 2 ||
      !video.videoWidth ||
      busyRef.current
    ) {
      return;
    }

    busyRef.current = true;

    try {
      const scale = Math.min(1, 960 / video.videoWidth);

      canvas.width = Math.round(video.videoWidth * scale);
      canvas.height = Math.round(video.videoHeight * scale);

      const context = canvas.getContext("2d");

      context.drawImage(
        video,
        0,
        0,
        canvas.width,
        canvas.height
      );

      const blob = await new Promise((resolve) => {
        canvas.toBlob(resolve, "image/jpeg", 0.75);
      });

      if (!blob) {
        throw new Error("Could not capture camera frame.");
      }

      const formData = new FormData();
      formData.append("image", blob, "camera-frame.jpg");

      const response = await fetch(API_URL, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(data.message || "Live detection failed.");
      }

      setDetections(data.detections || []);
      setTotalDetected(data.total_detections || 0);
      setStatus("Live scanner active");
      setError("");
    } catch (err) {
      console.error("Live scan error:", err);
      setError(err.message || "Could not connect to Python backend.");
      setStatus("Connection problem");
    } finally {
      busyRef.current = false;
    }
  }, []);

  // Periodic frame scanning
  useEffect(() => {
    if (!running) return;

    const interval = setInterval(() => {
      scanFrame();
    }, 800);

    return () => clearInterval(interval);
  }, [running, scanFrame]);

  // Release camera on component unmount
  useEffect(() => {
    return () => {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((track) => track.stop());
        streamRef.current = null;
      }
    };
  }, []);

  return (
    <section className="live-scanner-page">
      <div className="live-scanner-header">
        <div>
          <p className="live-eyebrow">SCANIQ COMPUTER VISION</p>
          <h2>Live QR & Barcode Scanner</h2>
          <p className="live-description">
            Real-time multi-format code detection powered by OpenCV and ZXing-C++.
          </p>
        </div>

        <div className={`live-status ${running ? "active" : ""}`}>
          <span className="status-dot"></span>
          {status}
        </div>
      </div>

      <div className="live-scanner-layout">
        <div className="camera-card">
          <div className="camera-card-header">
            <div>
              <Camera size={18} />
              <strong>Camera Preview</strong>
            </div>

            <span className="camera-label">
              {running ? "LIVE" : "STANDBY"}
            </span>
          </div>

          <div className="camera-view">
            {/* Video stays mounted so videoRef is available before startup */}
            <video
              ref={videoRef}
              autoPlay
              playsInline
              muted
              className="camera-video"
              style={{ display: running ? "block" : "none" }}
            />

            {!running && (
              <div className="camera-placeholder">
                {cameraLoading ? (
                  <RefreshCw size={55} className="camera-loading-icon" />
                ) : (
                  <CameraOff size={55} />
                )}

                <h3>
                  {cameraLoading
                    ? "Connecting to camera..."
                    : "Camera is not active"}
                </h3>

                <p>
                  {cameraLoading
                    ? "Please wait while webcam initializes."
                    : "Start the scanner to access your webcam."}
                </p>
              </div>
            )}

            {running && (
              <svg
                className="detection-overlay"
                viewBox={`0 0 ${
                  canvasRef.current?.width || 960
                } ${
                  canvasRef.current?.height || 540
                }`}
                preserveAspectRatio="none"
              >
                {detections.map((item, index) => {
                  if (!item.points || item.points.length < 4) {
                    return null;
                  }

                  const isQR = item.type === "QR Code";
                  const color = isQR ? "#ff9b45" : "#42e5a1";

                  const points = item.points
                    .map((point) => `${point[0]},${point[1]}`)
                    .join(" ");

                  const centerX =
                    item.points.reduce((sum, point) => sum + point[0], 0) /
                    item.points.length;

                  const centerY =
                    item.points.reduce((sum, point) => sum + point[1], 0) /
                    item.points.length;

                  return (
                    <g key={`${item.type}-${item.data}-${index}`}>
                      <polygon
                        points={points}
                        fill="none"
                        stroke={color}
                        strokeWidth="3"
                      />

                      <circle
                        cx={centerX}
                        cy={centerY}
                        r="19"
                        fill="none"
                        stroke={color}
                        strokeWidth="3"
                        className="success-ring"
                      />

                      <circle
                        cx={centerX}
                        cy={centerY}
                        r="5"
                        fill={color}
                      />
                    </g>
                  );
                })}
              </svg>
            )}
          </div>

          <canvas ref={canvasRef} style={{ display: "none" }} />

          <div className="camera-controls">
            {!running ? (
              <button
                className="start-camera-btn"
                onClick={startCamera}
                disabled={cameraLoading}
              >
                <Camera size={19} />
                {cameraLoading ? "Starting Camera..." : "Launch Scanner"}
              </button>
            ) : (
              <button
                className="stop-camera-btn"
                onClick={stopCamera}
              >
                <CameraOff size={19} />
                Stop Scanner
              </button>
            )}

            <button
              className="reset-camera-btn"
              onClick={() => {
                setDetections([]);
                setTotalDetected(0);
                setError("");
              }}
            >
              <RefreshCw size={17} />
              Clear Results
            </button>
          </div>

          {error && (
            <div className="scanner-error">
              <AlertCircle size={18} />
              {error}
            </div>
          )}
        </div>

        <div className="detection-card">
          <div className="detection-card-header">
            <div>
              <ScanLine size={19} />
              <strong>Detection Results</strong>
            </div>

            <span>{totalDetected} Found</span>
          </div>

          <div className="detection-summary">
            <div>
              <span>Current frame</span>
              <strong>{totalDetected}</strong>
            </div>

            <div>
              <span>Scanner status</span>
              <strong>{running ? "Active" : "Offline"}</strong>
            </div>
          </div>

          <div className="detection-list">
            {detections.length === 0 ? (
              <div className="empty-detections">
                <ScanLine size={38} />
                <p>No codes detected yet.</p>
                <span>Show a QR code or barcode to your camera.</span>
              </div>
            ) : (
              detections.map((item, index) => (
                <div
                  className="detection-item"
                  key={`${item.type}-${item.data}-${index}`}
                >
                  <div className="detection-item-heading">
                    <ShieldCheck
                      size={18}
                      color={
                        item.type === "QR Code"
                          ? "#ff9b45"
                          : "#42e5a1"
                      }
                    />
                    <strong>{item.type}</strong>
                  </div>

                  <p>{item.data}</p>

                  <span className="decoded-label">
                    Successfully decoded
                  </span>
                </div>
              ))
            )}
          </div>

          <p className="csv-note">
            <ShieldCheck size={15} />
            New detections are saved to CSV history by Python backend.
          </p>
        </div>
      </div>
    </section>
  );
}
