
import { useCallback, useEffect, useMemo, useState } from "react";
import { motion } from "framer-motion";
import {
  History,
  Search,
  RefreshCw,
  Download,
  FileSpreadsheet,
  FileText,
  FileDown,
  QrCode,
  Barcode,
  CalendarDays,
  AlertCircle,
  CheckCircle2,
  Filter,
  X,
  Copy,
  Eye,
  Clock,
  Hash,
} from "lucide-react";

const API_BASE = "http://127.0.0.1:5000/api";

const styles = {
  page: {
    color: "#e8edff",
    width: "100%",
  },
  heading: {
    marginBottom: 24,
  },
  kicker: {
    color: "#829dff",
    fontSize: 11,
    fontWeight: 700,
    letterSpacing: 2,
    marginBottom: 8,
  },
  title: {
    fontSize: 25,
    fontWeight: 700,
    margin: "0 0 8px",
  },
  subtitle: {
    color: "#929dbb",
    fontSize: 14,
    margin: 0,
  },
  panel: {
    background: "rgba(17, 25, 48, 0.78)",
    border: "1px solid rgba(140, 160, 220, 0.13)",
    borderRadius: 16,
    padding: 20,
    marginBottom: 22,
  },
  button: {
    display: "inline-flex",
    alignItems: "center",
    justifyContent: "center",
    gap: 9,
    padding: "11px 15px",
    borderRadius: 10,
    border: "1px solid rgba(140,160,220,0.2)",
    background: "rgba(105,130,210,0.12)",
    color: "#e8edff",
    cursor: "pointer",
    fontSize: 13,
    fontWeight: 600,
  },
  input: {
    width: "100%",
    minWidth: 180,
    padding: "12px 13px",
    borderRadius: 10,
    border: "1px solid rgba(140,160,220,0.2)",
    background: "#111a32",
    color: "#e8edff",
    outline: "none",
    fontSize: 13,
  },
  table: {
    width: "100%",
    borderCollapse: "collapse",
    textAlign: "left",
    minWidth: 700,
  },
  th: {
    padding: "14px 12px",
    color: "#8996b8",
    fontSize: 11,
    letterSpacing: 1,
    borderBottom: "1px solid rgba(255,255,255,0.1)",
    whiteSpace: "nowrap",
  },
  td: {
    padding: "14px 12px",
    fontSize: 13,
    color: "#dce4ff",
    borderBottom: "1px solid rgba(255,255,255,0.06)",
  },
};

const exportOptions = [
  {
    format: "csv",
    title: "CSV Report",
    description: "Download scan records as a CSV file.",
    extension: "CSV",
    icon: FileText,
  },
  {
    format: "excel",
    title: "Excel Report",
    description: "Download an organized Excel spreadsheet.",
    extension: "XLSX",
    icon: FileSpreadsheet,
  },
  {
    format: "pdf",
    title: "PDF Report",
    description: "Download a formatted PDF document.",
    extension: "PDF",
    icon: FileDown,
  },
];

function ScanHistory() {
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [downloading, setDownloading] = useState("");
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("All");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  // Scan details modal state
  const [selectedRecord, setSelectedRecord] = useState(null);
  const [copyMessage, setCopyMessage] = useState("");

  const loadHistory = useCallback(async () => {
    setRefreshing(true);
    setError("");

    try {
      const response = await fetch(`${API_BASE}/history`);

      if (!response.ok) {
        throw new Error(`History request failed (${response.status})`);
      }

      const data = await response.json();

      if (!data.success) {
        throw new Error(data.message || "Could not load scan history.");
      }

      setHistory(data.history || []);
    } catch (err) {
      setError(err.message || "Unable to connect to the backend.");
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadHistory();
  }, [loadHistory]);

  // Automatically get available barcode and QR formats.
  const codeTypes = useMemo(() => {
    const types = history
      .map((record) => String(record["Code Type"] || "").trim())
      .filter(Boolean);

    return [...new Set(types)].sort((a, b) => a.localeCompare(b));
  }, [history]);

  // Search, code type and date filtering.
  const filteredHistory = useMemo(() => {
    const query = search.trim().toLowerCase();

    return history.filter((record) => {
      const type = String(record["Code Type"] || "");
      const data = String(record["Decoded Data"] || "");
      const date = String(record.Date || "");
      const time = String(record.Time || "");

      const matchesSearch =
        type.toLowerCase().includes(query) ||
        data.toLowerCase().includes(query) ||
        date.toLowerCase().includes(query) ||
        time.toLowerCase().includes(query);

      const matchesType = filter === "All" || type === filter;

      const matchesFrom = !dateFrom || date >= dateFrom;
      const matchesTo = !dateTo || date <= dateTo;

      return matchesSearch && matchesType && matchesFrom && matchesTo;
    });
  }, [history, search, filter, dateFrom, dateTo]);

  const clearFilters = () => {
    setSearch("");
    setFilter("All");
    setDateFrom("");
    setDateTo("");
  };

  // Open scan details.
  const openDetails = (record) => {
    setSelectedRecord(record);
    setCopyMessage("");
  };

  // Close scan details.
  const closeDetails = () => {
    setSelectedRecord(null);
    setCopyMessage("");
  };

  // Copy decoded data.
  const copyDecodedData = async () => {
    if (!selectedRecord) return;

    const decodedData = String(
      selectedRecord["Decoded Data"] || ""
    );

    try {
      await navigator.clipboard.writeText(decodedData);
      setCopyMessage("Decoded data copied successfully!");
    } catch {
      setCopyMessage(
        "Copy unavailable. Please select and copy the data manually."
      );
    }
  };

  // Close modal with Escape key.
  useEffect(() => {
    if (!selectedRecord) return;

    const handleKeyDown = (event) => {
      if (event.key === "Escape") {
        closeDetails();
      }
    };

    window.addEventListener("keydown", handleKeyDown);

    return () => {
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [selectedRecord]);

  // CSV, Excel and PDF report downloads.
  const downloadReport = async (format) => {
    setDownloading(format);
    setError("");
    setSuccess("");

    try {
      const response = await fetch(`${API_BASE}/export/${format}`);

      if (!response.ok) {
        let message = `Export failed (${response.status})`;

        try {
          const data = await response.json();
          message = data.message || message;
        } catch {
          // Keep default error message.
        }

        throw new Error(message);
      }

      const blob = await response.blob();

      if (!blob.size) {
        throw new Error("The downloaded report is empty.");
      }

      const fileNames = {
        csv: "SCANIQ_Scan_History.csv",
        excel: "SCANIQ_Scan_History.xlsx",
        pdf: "SCANIQ_Scan_History.pdf",
      };

      const url = window.URL.createObjectURL(blob);
      const link = document.createElement("a");

      link.href = url;
      link.download = fileNames[format];

      document.body.appendChild(link);
      link.click();
      link.remove();

      window.setTimeout(() => {
        window.URL.revokeObjectURL(url);
      }, 1000);

      setSuccess(
        `${format.toUpperCase()} report downloaded successfully.`
      );
    } catch (err) {
      setError(err.message || "Report download failed.");
    } finally {
      setDownloading("");
    }
  };

  const isQR = (type) =>
    String(type || "").toLowerCase().includes("qr");

  return (
    <div style={styles.page}>
      {/* PAGE HEADER */}
      <motion.div
        style={styles.heading}
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
      >
        <p style={styles.kicker}>SCANNER DATABASE</p>
        <h2 style={styles.title}>Scan History & Reports</h2>
        <p style={styles.subtitle}>
          Review your recorded QR and barcode detections and export reports.
        </p>
      </motion.div>

      {/* REPORT EXPORT SECTION */}
      <section style={styles.panel}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 15,
            flexWrap: "wrap",
            marginBottom: 18,
          }}
        >
          <div>
            <p style={styles.kicker}>REPORT CENTER</p>
            <h3 style={{ margin: 0, fontSize: 18 }}>
              Export your scan data
            </h3>
          </div>

          <span style={{ color: "#929dbb", fontSize: 12 }}>
            {history.length} records loaded
          </span>
        </div>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(210px, 1fr))",
            gap: 14,
          }}
        >
          {exportOptions.map((option) => {
            const Icon = option.icon;
            const isDownloading = downloading === option.format;

            return (
              <div
                key={option.format}
                style={{
                  padding: 17,
                  borderRadius: 13,
                  background: "rgba(105,130,210,0.07)",
                  border: "1px solid rgba(140,160,220,0.13)",
                }}
              >
                <div
                  style={{
                    display: "flex",
                    alignItems: "center",
                    justifyContent: "space-between",
                    marginBottom: 15,
                  }}
                >
                  <span
                    style={{
                      width: 40,
                      height: 40,
                      display: "grid",
                      placeItems: "center",
                      borderRadius: 11,
                      background: "rgba(105,130,255,0.14)",
                      color: "#9eb2ff",
                    }}
                  >
                    <Icon size={21} />
                  </span>

                  <span
                    style={{
                      color: "#9eb2ff",
                      fontSize: 10,
                      fontWeight: 800,
                      letterSpacing: 1,
                    }}
                  >
                    {option.extension}
                  </span>
                </div>

                <h4 style={{ margin: "0 0 7px", fontSize: 15 }}>
                  {option.title}
                </h4>

                <p
                  style={{
                    color: "#929dbb",
                    fontSize: 12,
                    lineHeight: 1.6,
                    minHeight: 38,
                    margin: "0 0 15px",
                  }}
                >
                  {option.description}
                </p>

                <button
                  style={{
                    ...styles.button,
                    width: "100%",
                    opacity: downloading ? 0.65 : 1,
                    cursor: downloading ? "not-allowed" : "pointer",
                  }}
                  disabled={Boolean(downloading)}
                  onClick={() => downloadReport(option.format)}
                >
                  {isDownloading ? (
                    <RefreshCw size={15} />
                  ) : (
                    <Download size={15} />
                  )}

                  {isDownloading ? "Preparing..." : "Download Report"}
                </button>
              </div>
            );
          })}
        </div>
      </section>

      {/* ERROR MESSAGE */}
      {error && (
        <div
          role="alert"
          style={{
            ...styles.panel,
            display: "flex",
            gap: 10,
            alignItems: "center",
            color: "#ff8791",
            borderColor: "rgba(240,91,104,0.3)",
          }}
        >
          <AlertCircle size={19} />
          <span style={{ fontSize: 13 }}>{error}</span>
        </div>
      )}

      {/* SUCCESS MESSAGE */}
      {success && (
        <div
          role="status"
          style={{
            ...styles.panel,
            display: "flex",
            gap: 10,
            alignItems: "center",
            color: "#35d69a",
            borderColor: "rgba(53,214,154,0.25)",
          }}
        >
          <CheckCircle2 size={19} />
          <span style={{ fontSize: 13 }}>{success}</span>
        </div>
      )}

      {/* SCAN HISTORY SECTION */}
      <section style={styles.panel}>
        <div
          style={{
            display: "flex",
            justifyContent: "space-between",
            alignItems: "center",
            gap: 15,
            flexWrap: "wrap",
            marginBottom: 20,
          }}
        >
          <div>
            <p style={styles.kicker}>DETECTION RECORDS</p>
            <h3 style={{ margin: 0, fontSize: 18 }}>
              All scan activity
            </h3>
          </div>

          <button
            style={{
              ...styles.button,
              opacity: refreshing ? 0.6 : 1,
            }}
            onClick={loadHistory}
            disabled={refreshing}
          >
            <RefreshCw
              size={15}
              className={refreshing ? "refresh-icon" : ""}
            />
            Refresh
          </button>
        </div>

        {/* ADVANCED FILTERS */}
        <div
          style={{
            padding: 17,
            borderRadius: 13,
            background: "rgba(105,130,210,0.06)",
            border: "1px solid rgba(140,160,220,0.12)",
            marginBottom: 20,
          }}
        >
          <div
            style={{
              display: "flex",
              justifyContent: "space-between",
              alignItems: "center",
              gap: 12,
              flexWrap: "wrap",
              marginBottom: 15,
            }}
          >
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 9,
                color: "#cbd6f5",
                fontWeight: 700,
                fontSize: 13,
              }}
            >
              <Filter size={16} color="#829dff" />
              Advanced Filters
            </div>

            <button
              style={{
                ...styles.button,
                padding: "8px 11px",
                fontSize: 12,
              }}
              onClick={clearFilters}
            >
              <X size={14} />
              Clear Filters
            </button>
          </div>

          <div
            style={{
              display: "grid",
              gridTemplateColumns: "repeat(auto-fit, minmax(180px, 1fr))",
              gap: 13,
            }}
          >
            <div style={{ position: "relative" }}>
              <label
                style={{
                  display: "block",
                  color: "#929dbb",
                  fontSize: 11,
                  marginBottom: 7,
                }}
              >
                SEARCH RECORDS
              </label>

              <Search
                size={16}
                style={{
                  position: "absolute",
                  left: 12,
                  top: 38,
                  color: "#8290b2",
                }}
              />

              <input
                style={{ ...styles.input, paddingLeft: 37 }}
                value={search}
                onChange={(event) => setSearch(event.target.value)}
                placeholder="Search code, date or time..."
              />
            </div>

            <div>
              <label
                style={{
                  display: "block",
                  color: "#929dbb",
                  fontSize: 11,
                  marginBottom: 7,
                }}
              >
                CODE TYPE
              </label>

              <select
                style={styles.input}
                value={filter}
                onChange={(event) => setFilter(event.target.value)}
              >
                <option value="All">All code types</option>

                {codeTypes.map((type) => (
                  <option key={type} value={type}>
                    {type}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label
                style={{
                  display: "block",
                  color: "#929dbb",
                  fontSize: 11,
                  marginBottom: 7,
                }}
              >
                DATE FROM
              </label>

              <input
                type="date"
                style={styles.input}
                value={dateFrom}
                max={dateTo || undefined}
                onChange={(event) => setDateFrom(event.target.value)}
              />
            </div>

            <div>
              <label
                style={{
                  display: "block",
                  color: "#929dbb",
                  fontSize: 11,
                  marginBottom: 7,
                }}
              >
                DATE TO
              </label>

              <input
                type="date"
                style={styles.input}
                value={dateTo}
                min={dateFrom || undefined}
                onChange={(event) => setDateTo(event.target.value)}
              />
            </div>
          </div>
        </div>

        {/* RESULT COUNTS */}
        <div
          style={{
            display: "flex",
            gap: 18,
            flexWrap: "wrap",
            marginBottom: 17,
            color: "#9aa8ca",
            fontSize: 12,
          }}
        >
          <span>
            <History size={14} style={{ verticalAlign: "middle" }} />{" "}
            {history.length} loaded records
          </span>

          <span>
            <Search size={14} style={{ verticalAlign: "middle" }} />{" "}
            {filteredHistory.length} matching records
          </span>

          <span>
            <CalendarDays size={14} style={{ verticalAlign: "middle" }} />{" "}
            {dateFrom || dateTo
              ? `${dateFrom || "Any date"} → ${dateTo || "Any date"}`
              : "All dates"}
          </span>
        </div>

        {/* HISTORY TABLE */}
        {loading ? (
          <p style={{ color: "#9aa8ca", padding: 18 }}>
            Loading scan history...
          </p>
        ) : filteredHistory.length === 0 ? (
          <div
            style={{
              textAlign: "center",
              padding: "38px 15px",
              color: "#929dbb",
            }}
          >
            <History
              size={32}
              style={{ marginBottom: 12, opacity: 0.6 }}
            />

            <p style={{ margin: 0, fontSize: 14 }}>
              {history.length === 0
                ? "No scan records found. Scan a QR code or barcode first."
                : "No records match your filters. Try changing or clearing them."}
            </p>
          </div>
        ) : (
          <div style={{ overflowX: "auto" }}>
            <table style={styles.table}>
              <thead>
                <tr>
                  <th style={styles.th}>CODE TYPE</th>
                  <th style={styles.th}>DECODED DATA</th>
                  <th style={styles.th}>DATE</th>
                  <th style={styles.th}>TIME</th>
                  <th style={styles.th}>ACTION</th>
                </tr>
              </thead>

              <tbody>
                {filteredHistory.map((record, index) => {
                  const type = record["Code Type"] || "Unknown";
                  const qrCode = isQR(type);

                  return (
                    <tr
                      key={record["Detection ID"] || index}
                      onClick={() => openDetails(record)}
                      title="Click to view scan details"
                      style={{
                        cursor: "pointer",
                        transition: "background 0.2s ease",
                      }}
                    >
                      <td style={styles.td}>
                        <span
                          style={{
                            display: "inline-flex",
                            alignItems: "center",
                            gap: 7,
                            padding: "6px 9px",
                            borderRadius: 7,
                            background: qrCode
                              ? "rgba(160,110,255,0.12)"
                              : "rgba(53,190,210,0.12)",
                            color: qrCode ? "#c3a5ff" : "#75dce8",
                            fontSize: 11,
                            fontWeight: 700,
                            whiteSpace: "nowrap",
                          }}
                        >
                          {qrCode ? (
                            <QrCode size={13} />
                          ) : (
                            <Barcode size={13} />
                          )}

                          {type}
                        </span>
                      </td>

                      <td
                        style={{
                          ...styles.td,
                          maxWidth: 330,
                          overflow: "hidden",
                          textOverflow: "ellipsis",
                          whiteSpace: "nowrap",
                        }}
                        title={record["Decoded Data"] || ""}
                      >
                        {record["Decoded Data"] || "—"}
                      </td>

                      <td style={styles.td}>
                        <CalendarDays
                          size={13}
                          style={{
                            verticalAlign: "middle",
                            marginRight: 6,
                            color: "#829dff",
                          }}
                        />
                        {record.Date || "—"}
                      </td>

                      <td style={styles.td}>
                        {record.Time || "—"}
                      </td>

                      <td style={styles.td}>
                        <button
                          type="button"
                          style={{
                            ...styles.button,
                            padding: "7px 10px",
                            fontSize: 11,
                          }}
                          onClick={(event) => {
                            event.stopPropagation();
                            openDetails(record);
                          }}
                        >
                          <Eye size={14} />
                          View
                        </button>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* SCAN DETAILS MODAL */}
      {selectedRecord && (
        <div
          onClick={closeDetails}
          style={{
            position: "fixed",
            inset: 0,
            zIndex: 9999,
            background: "rgba(3, 7, 18, 0.78)",
            backdropFilter: "blur(7px)",
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            padding: 18,
          }}
        >
          <motion.div
            role="dialog"
            aria-modal="true"
            aria-labelledby="scan-details-title"
            initial={{ opacity: 0, y: 20, scale: 0.97 }}
            animate={{ opacity: 1, y: 0, scale: 1 }}
            transition={{ duration: 0.2 }}
            onClick={(event) => event.stopPropagation()}
            style={{
              width: "100%",
              maxWidth: 580,
              maxHeight: "85vh",
              overflowY: "auto",
              background: "#111a32",
              border: "1px solid rgba(140,160,220,0.22)",
              borderRadius: 18,
              padding: 24,
              boxShadow: "0 25px 80px rgba(0,0,0,0.5)",
            }}
          >
            {/* MODAL HEADER */}
            <div
              style={{
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                gap: 15,
                marginBottom: 22,
              }}
            >
              <div>
                <p style={styles.kicker}>SCAN INFORMATION</p>
                <h3
                  id="scan-details-title"
                  style={{ margin: 0, fontSize: 20 }}
                >
                  Scan Details
                </h3>
              </div>

              <button
                type="button"
                aria-label="Close scan details"
                onClick={closeDetails}
                style={{
                  ...styles.button,
                  width: 38,
                  height: 38,
                  padding: 0,
                  borderRadius: 10,
                }}
              >
                <X size={19} />
              </button>
            </div>

            {/* CODE TYPE */}
            <div
              style={{
                display: "flex",
                alignItems: "center",
                gap: 12,
                padding: 15,
                borderRadius: 12,
                background: "rgba(105,130,210,0.09)",
                border: "1px solid rgba(140,160,220,0.12)",
                marginBottom: 18,
              }}
            >
              <div
                style={{
                  width: 43,
                  height: 43,
                  display: "grid",
                  placeItems: "center",
                  borderRadius: 11,
                  background: isQR(selectedRecord["Code Type"])
                    ? "rgba(160,110,255,0.15)"
                    : "rgba(53,190,210,0.15)",
                  color: isQR(selectedRecord["Code Type"])
                    ? "#c3a5ff"
                    : "#75dce8",
                }}
              >
                {isQR(selectedRecord["Code Type"]) ? (
                  <QrCode size={23} />
                ) : (
                  <Barcode size={23} />
                )}
              </div>

              <div>
                <p
                  style={{
                    margin: "0 0 5px",
                    color: "#929dbb",
                    fontSize: 11,
                  }}
                >
                  DETECTED CODE TYPE
                </p>

                <h4 style={{ margin: 0, fontSize: 16 }}>
                  {selectedRecord["Code Type"] || "Unknown"}
                </h4>
              </div>
            </div>

            {/* DETECTION ID */}
            <div style={{ marginBottom: 16 }}>
              <label
                style={{
                  display: "flex",
                  alignItems: "center",
                  gap: 7,
                  color: "#929dbb",
                  fontSize: 11,
                  fontWeight: 700,
                  marginBottom: 8,
                }}
              >
                <Hash size={14} />
                DETECTION ID
              </label>

              <div
                style={{
                  padding: 13,
                  borderRadius: 10,
                  background: "#0b1225",
                  border: "1px solid rgba(140,160,220,0.13)",
                  color: "#dce4ff",
                  fontSize: 13,
                  overflowWrap: "anywhere",
                }}
              >
                {selectedRecord["Detection ID"] || "Not available"}
              </div>
            </div>

            {/* DATE AND TIME */}
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(auto-fit, minmax(150px, 1fr))",
                gap: 12,
                marginBottom: 18,
              }}
            >
              <div
                style={{
                  padding: 13,
                  borderRadius: 10,
                  background: "#0b1225",
                  border: "1px solid rgba(140,160,220,0.13)",
                }}
              >
                <p
                  style={{
                    margin: "0 0 8px",
                    color: "#929dbb",
                    fontSize: 11,
                  }}
                >
                  <CalendarDays
                    size={13}
                    style={{ verticalAlign: "middle", marginRight: 6 }}
                  />
                  SCAN DATE
                </p>

                <strong style={{ fontSize: 13 }}>
                  {selectedRecord.Date || "Not available"}
                </strong>
              </div>

              <div
                style={{
                  padding: 13,
                  borderRadius: 10,
                  background: "#0b1225",
                  border: "1px solid rgba(140,160,220,0.13)",
                }}
              >
                <p
                  style={{
                    margin: "0 0 8px",
                    color: "#929dbb",
                    fontSize: 11,
                  }}
                >
                  <Clock
                    size={13}
                    style={{ verticalAlign: "middle", marginRight: 6 }}
                  />
                  SCAN TIME
                </p>

                <strong style={{ fontSize: 13 }}>
                  {selectedRecord.Time || "Not available"}
                </strong>
              </div>
            </div>

            {/* COMPLETE DECODED DATA */}
            <div style={{ marginBottom: 18 }}>
              <div
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  alignItems: "center",
                  gap: 10,
                  flexWrap: "wrap",
                  marginBottom: 9,
                }}
              >
                <label
                  style={{
                    color: "#929dbb",
                    fontSize: 11,
                    fontWeight: 700,
                  }}
                >
                  COMPLETE DECODED DATA
                </label>

                <span
                  style={{
                    color: "#829dff",
                    fontSize: 11,
                  }}
                >
                  {String(selectedRecord["Decoded Data"] || "").length} characters
                </span>
              </div>

              <pre
                style={{
                  margin: 0,
                  padding: 15,
                  minHeight: 90,
                  maxHeight: 220,
                  overflowY: "auto",
                  overflowWrap: "anywhere",
                  whiteSpace: "pre-wrap",
                  wordBreak: "break-word",
                  borderRadius: 11,
                  background: "#080f20",
                  border: "1px solid rgba(140,160,220,0.15)",
                  color: "#dce4ff",
                  fontSize: 13,
                  lineHeight: 1.7,
                  fontFamily: "Consolas, monospace",
                }}
              >
                {selectedRecord["Decoded Data"] || "No decoded data available."}
              </pre>
            </div>

            {/* COPY BUTTON */}
            <button
              type="button"
              onClick={copyDecodedData}
              disabled={!selectedRecord["Decoded Data"]}
              style={{
                ...styles.button,
                width: "100%",
                padding: 13,
                background: "rgba(105,130,255,0.17)",
                borderColor: "rgba(130,157,255,0.3)",
                opacity: selectedRecord["Decoded Data"] ? 1 : 0.5,
              }}
            >
              <Copy size={16} />
              Copy Decoded Data
            </button>

            {copyMessage && (
              <p
                role="status"
                style={{
                  margin: "12px 0 0",
                  textAlign: "center",
                  fontSize: 12,
                  color: copyMessage.startsWith("Decoded")
                    ? "#35d69a"
                    : "#ffbd72",
                }}
              >
                {copyMessage}
              </p>
            )}
          </motion.div>
        </div>
      )}

      {/* FOOTER */}
      <p
        style={{
          color: "#7886a8",
          fontSize: 12,
          textAlign: "center",
          padding: "5px 0 20px",
        }}
      >
        SCANIQ · Scan history and report management
      </p>
    </div>
  );
}

export default ScanHistory;
