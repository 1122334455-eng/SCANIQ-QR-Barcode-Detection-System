
import { useState } from "react";
import { Upload, ScanLine, Image as ImageIcon, RefreshCw } from "lucide-react";

const API_URL = "http://127.0.0.1:5000/api/scan/image";

export default function ImageScanner() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState("");
  const [resultImage, setResultImage] = useState("");
  const [results, setResults] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFile = (selectedFile) => {
    if (!selectedFile) return;

    if (!selectedFile.type.startsWith("image/")) {
      setError("Please select a valid image file.");
      return;
    }

    setFile(selectedFile);
    setPreview(URL.createObjectURL(selectedFile));
    setResultImage("");
    setResults([]);
    setError("");
  };

  const scanImage = async () => {
    if (!file) {
      setError("Please upload an image first.");
      return;
    }

    setLoading(true);
    setError("");

    try {
      const formData = new FormData();
      formData.append("image", file);

      const response = await fetch(API_URL, {
        method: "POST",
        body: formData,
      });

      const data = await response.json();

      if (!response.ok || !data.success) {
        throw new Error(data.message || "Image scanning failed.");
      }

      setResults(data.detections || []);
      setResultImage(data.annotated_image || "");
    } catch (err) {
      setError(err.message || "Could not connect to Python backend.");
    } finally {
      setLoading(false);
    }
  };

  const resetScanner = () => {
    setFile(null);
    setPreview("");
    setResultImage("");
    setResults([]);
    setError("");
  };

  return (
    <section style={{ color: "#e8edff" }}>
      <div style={{ marginBottom: 25 }}>
        <p style={{ color: "#829dff", fontSize: 12, letterSpacing: 2 }}>
          COMPUTER VISION MODULE
        </p>
        <h2>Image Scanner</h2>
        <p style={{ color: "#98a4bd" }}>
          Upload an image to detect multiple QR codes and barcodes.
        </p>
      </div>

      <div
        style={{
          background: "#111827",
          border: "1px solid #29344b",
          borderRadius: 16,
          padding: 25,
        }}
      >
        <label
          style={{
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            justifyContent: "center",
            minHeight: 210,
            border: "2px dashed #53658c",
            borderRadius: 12,
            cursor: "pointer",
            padding: 20,
          }}
        >
          <Upload size={36} color="#829dff" />
          <h3>Upload an image</h3>
          <p style={{ color: "#98a4bd" }}>
            Select a QR code or barcode image
          </p>

          <input
            type="file"
            accept="image/*"
            hidden
            onChange={(event) => handleFile(event.target.files[0])}
          />
        </label>

        {preview && (
          <div style={{ marginTop: 22 }}>
            <h3>Selected Image</h3>
            <img
              src={preview}
              alt="Selected upload"
              style={{
                maxWidth: "100%",
                maxHeight: 350,
                borderRadius: 10,
                display: "block",
              }}
            />
            <p style={{ color: "#98a4bd" }}>{file?.name}</p>
          </div>
        )}

        {error && (
          <p style={{ color: "#ff7180", marginTop: 15 }}>{error}</p>
        )}

        <div style={{ display: "flex", gap: 12, marginTop: 22 }}>
          <button
            onClick={scanImage}
            disabled={!file || loading}
            style={{
              background: "#596cf5",
              color: "white",
              border: 0,
              padding: "12px 20px",
              borderRadius: 9,
              cursor: "pointer",
              display: "flex",
              alignItems: "center",
              gap: 8,
              opacity: !file || loading ? 0.5 : 1,
            }}
          >
            <ScanLine size={18} />
            {loading ? "Scanning..." : "Start Detection"}
          </button>

          <button
            onClick={resetScanner}
            style={{
              background: "#202b40",
              color: "white",
              border: "1px solid #34415b",
              padding: "12px 18px",
              borderRadius: 9,
              cursor: "pointer",
              display: "flex",
              alignItems: "center",
              gap: 8,
            }}
          >
            <RefreshCw size={17} />
            Reset
          </button>
        </div>
      </div>

      {resultImage && (
        <div
          style={{
            marginTop: 25,
            background: "#111827",
            border: "1px solid #29344b",
            borderRadius: 16,
            padding: 25,
          }}
        >
          <h3>Detection Result</h3>

          <p style={{ color: "#35d69a" }}>
            {results.length} code(s) detected successfully.
          </p>

          <img
            src={resultImage}
            alt="Annotated detection result"
            style={{
              width: "100%",
              maxHeight: 450,
              objectFit: "contain",
              borderRadius: 10,
            }}
          />

          <h3 style={{ marginTop: 25 }}>Decoded Results</h3>

          {results.length === 0 ? (
            <p style={{ color: "#98a4bd" }}>
              No QR codes or barcodes detected.
            </p>
          ) : (
            results.map((item, index) => (
              <div
                key={`${item.type}-${index}`}
                style={{
                  padding: 14,
                  marginTop: 10,
                  background: "#1b263a",
                  borderRadius: 9,
                }}
              >
                <strong>{item.type}</strong>
                <p style={{ overflowWrap: "anywhere" }}>
                  {item.data}
                </p>
              </div>
            ))
          )}
        </div>
      )}
    </section>
  );
}
