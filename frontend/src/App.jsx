
import { useState, useEffect, useCallback } from "react";
import { motion } from "framer-motion";
import {
  ScanLine,
  Camera,
  Image as ImageIcon,
  ChartNoAxesCombined,
  History,
  Settings,
  Menu,
  Bell,
  ArrowUpRight,
  QrCode,
  Barcode,
  Activity,
  ShieldCheck,
  Zap,
  RefreshCw,
} from "lucide-react";

import ImageScanner from "./ImageScanner";
import LiveScanner from "./LiveScanner";
import ScanHistory from "./ScanHistory";
import "./index.css";

const API_BASE = "http://127.0.0.1:5000/api";

const navigation = [
  { name: "Overview", icon: ChartNoAxesCombined },
  { name: "Live Scanner", icon: Camera },
  { name: "Image Scanner", icon: ImageIcon },
  { name: "Scan History", icon: History },
  { name: "Settings", icon: Settings },
];

function App() {
  const [activePage, setActivePage] = useState("Overview");
  const [menuOpen, setMenuOpen] = useState(false);

  const [analytics, setAnalytics] = useState({
    total_scans: 0,
    qr_scans: 0,
    barcode_scans: 0,
    unique_codes: 0,
  });

  const [history, setHistory] = useState([]);
  const [backendOnline, setBackendOnline] = useState(false);
  const [loading, setLoading] = useState(true);
  const [lastUpdated, setLastUpdated] = useState(null);
  const [refreshing, setRefreshing] = useState(false);

  const loadDashboardData = useCallback(async () => {
    setRefreshing(true);

    try {
      const [healthResponse, analyticsResponse, historyResponse] =
        await Promise.all([
          fetch(`${API_BASE}/health`),
          fetch(`${API_BASE}/analytics`),
          fetch(`${API_BASE}/history`),
        ]);

      if (!healthResponse.ok) {
        throw new Error("Backend health check failed.");
      }

      const healthData = await healthResponse.json();
      setBackendOnline(healthData.status === "online");

      if (!analyticsResponse.ok) {
        throw new Error("Analytics API request failed.");
      }

      const analyticsData = await analyticsResponse.json();

      if (analyticsData.success) {
        setAnalytics({
          total_scans: analyticsData.total_scans ?? 0,
          qr_scans: analyticsData.qr_scans ?? 0,
          barcode_scans: analyticsData.barcode_scans ?? 0,
          unique_codes: analyticsData.unique_codes ?? 0,
        });
      }

      if (historyResponse.ok) {
        const historyData = await historyResponse.json();

        if (historyData.success) {
          setHistory(historyData.history ?? []);
        }
      }

      setLastUpdated(new Date());
    } catch (error) {
      console.error("Dashboard API Error:", error);
      setBackendOnline(false);
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  }, []);

  useEffect(() => {
    loadDashboardData();

    const interval = setInterval(loadDashboardData, 10000);

    return () => clearInterval(interval);
  }, [loadDashboardData]);

  const stats = [
    {
      icon: <ScanLine />,
      label: "Total Scan Events",
      value: analytics.total_scans,
      note: "Recorded scan events",
      color: "blue",
    },
    {
      icon: <QrCode />,
      label: "QR Code Scans",
      value: analytics.qr_scans,
      note: "QR detections recorded",
      color: "purple",
    },
    {
      icon: <Barcode />,
      label: "Barcode Scans",
      value: analytics.barcode_scans,
      note: "Barcode detections recorded",
      color: "cyan",
    },
    {
      icon: <ShieldCheck />,
      label: "Unique Codes",
      value: analytics.unique_codes,
      note: "Distinct code values",
      color: "green",
    },
  ];

  return (
    <main className="app-shell">
      <aside className={`sidebar ${menuOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon">
            <ScanLine size={25} />
          </div>

          <div>
            <h2>
              SCAN<span>IQ</span>
            </h2>
            <p>INTELLIGENT SCANNER</p>
          </div>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${
                  activePage === item.name ? "active" : ""
                }`}
                onClick={() => {
                  setActivePage(item.name);
                  setMenuOpen(false);
                }}
              >
                <Icon size={19} />
                <span>{item.name}</span>

                {activePage === item.name && (
                  <span className="active-indicator" />
                )}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="system-status">
            <span
              className="status-dot"
              style={{
                background: backendOnline ? "#35d69a" : "#f05b68",
              }}
            />

            <div>
              <strong>
                {backendOnline ? "System Online" : "Backend Offline"}
              </strong>

              <small>
                {backendOnline
                  ? "Python API connected"
                  : "Check Flask server"}
              </small>
            </div>
          </div>

          <div className="profile">
            <div className="avatar">SU</div>

            <div className="profile-info">
              <strong>Sharif Ullah</strong>
              <small>Administrator</small>
            </div>

            <Settings size={17} />
          </div>
        </div>
      </aside>

      <section className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="menu-button"
              onClick={() => setMenuOpen(!menuOpen)}
            >
              <Menu size={22} />
            </button>

            <div>
              <p className="breadcrumb">
                WORKSPACE / {activePage.toUpperCase()}
              </p>
              <h1>{activePage}</h1>
            </div>
          </div>

          <div className="topbar-actions">
            <button
              className="icon-button"
              onClick={loadDashboardData}
              title="Refresh dashboard"
              disabled={refreshing}
            >
              <RefreshCw
                size={18}
                className={refreshing ? "refresh-icon" : ""}
              />
            </button>

            <button className="icon-button notification">
              <Bell size={19} />
              <span />
            </button>

            <div className="top-avatar">SU</div>
          </div>
        </header>

        <div className="dashboard-content">
          {activePage === "Live Scanner" ? (
            <LiveScanner />
          ) : activePage === "Image Scanner" ? (
            <ImageScanner />
          ) : activePage === "Scan History" ? (
            <ScanHistory />
          ) : (
            <>
              <motion.section
                className="welcome-section"
                initial={{ opacity: 0, y: 20 }}
                animate={{ opacity: 1, y: 0 }}
                transition={{ duration: 0.6 }}
              >
                <div>
                  <div className="eyebrow">
                    <span className="eyebrow-line" />
                    NEXT GENERATION SCANNING
                  </div>

                  <h2>
                    Scan smarter.
                    <br />
                    <span>See beyond the code.</span>
                  </h2>

                  <p>
                    An intelligent QR and barcode detection platform.
                    Experience fast, accurate and seamless code recognition.
                  </p>

                  <div className="hero-actions">
                    <button
                      className="primary-button"
                      onClick={() => setActivePage("Live Scanner")}
                    >
                      <Camera size={18} />
                      Launch Scanner
                      <ArrowUpRight size={17} />
                    </button>

                    <button
                      className="secondary-button"
                      onClick={() => setActivePage("Image Scanner")}
                    >
                      <ImageIcon size={18} />
                      Scan an Image
                    </button>
                  </div>
                </div>

                <div className="hero-visual">
                  <div className="visual-glow" />
                  <div className="orbit orbit-one" />
                  <div className="orbit orbit-two" />

                  <div className="scanner-core">
                    <div className="core-inner">
                      <QrCode size={90} strokeWidth={1.1} />
                      <div className="scan-beam" />
                    </div>
                  </div>

                  <div className="floating-tag tag-top">
                    <span className="tag-dot" />
                    AI DETECTION
                  </div>

                  <div className="floating-tag tag-bottom">
                    <Zap size={14} />
                    REAL-TIME ENGINE
                  </div>

                  <div className="visual-cross cross-one">+</div>
                  <div className="visual-cross cross-two">+</div>
                </div>
              </motion.section>

              <section className="section-heading">
                <div>
                  <p className="section-kicker">PERFORMANCE OVERVIEW</p>
                  <h3>Scanning activity</h3>
                </div>

                <span className="live-label">
                  <span
                    className="status-dot"
                    style={{
                      background: backendOnline ? "#35d69a" : "#f05b68",
                    }}
                  />

                  {backendOnline
                    ? "SYSTEM CONNECTED"
                    : "BACKEND OFFLINE"}
                </span>
              </section>

              <section className="stats-grid">
                {stats.map((stat) => (
                  <StatCard
                    key={stat.label}
                    icon={stat.icon}
                    label={stat.label}
                    value={
                      loading ? "..." : stat.value.toLocaleString()
                    }
                    note={stat.note}
                    color={stat.color}
                  />
                ))}
              </section>

              <section className="bottom-grid">
                <div className="panel activity-panel">
                  <div className="panel-heading">
                    <div>
                      <p className="section-kicker">SCANNER MODULE</p>
                      <h3>Detection center</h3>
                    </div>

                    <Activity size={20} />
                  </div>

                  <div className="module-grid">
                    <ModuleCard
                      icon={<Camera />}
                      title="Live Camera"
                      description="Detect codes directly from your webcam."
                      onClick={() => setActivePage("Live Scanner")}
                    />

                    <ModuleCard
                      icon={<ImageIcon />}
                      title="Image Analysis"
                      description="Upload images for multi-code detection."
                      onClick={() => setActivePage("Image Scanner")}
                    />
                  </div>
                </div>

                <div className="panel system-panel">
                  <div className="panel-heading">
                    <div>
                      <p className="section-kicker">SYSTEM HEALTH</p>
                      <h3>Core services</h3>
                    </div>

                    <span className="health-icon">
                      <Activity size={18} />
                    </span>
                  </div>

                  <ServiceRow
                    icon={<ScanLine size={17} />}
                    title="Detection Engine"
                    subtitle="ZXing + OpenCV"
                  />

                  <ServiceRow
                    icon={<History size={17} />}
                    title="Scan History"
                    subtitle="CSV logging module"
                  />

                  <ServiceRow
                    icon={<Activity size={17} />}
                    title="Python API"
                    subtitle="Flask backend"
                    online={backendOnline}
                  />
                </div>
              </section>

              <section
                className="panel recent-panel"
                style={{ marginTop: 22 }}
              >
                <div className="panel-heading">
                  <div>
                    <p className="section-kicker">CSV DATABASE</p>
                    <h3>Recent scan activity</h3>
                  </div>

                  <button
                    className="icon-button"
                    onClick={loadDashboardData}
                    title="Refresh scan history"
                    disabled={refreshing}
                  >
                    <RefreshCw size={17} />
                  </button>
                </div>

                {loading ? (
                  <p style={{ padding: 16 }}>
                    Loading scan history...
                  </p>
                ) : history.length === 0 ? (
                  <p style={{ padding: 16 }}>
                    No scan records found. Scan a code to see activity here.
                  </p>
                ) : (
                  <div style={{ overflowX: "auto" }}>
                    <table
                      style={{
                        width: "100%",
                        borderCollapse: "collapse",
                        textAlign: "left",
                      }}
                    >
                      <thead>
                        <tr>
                          {[
                            "Code Type",
                            "Decoded Data",
                            "Date",
                            "Time",
                          ].map((heading) => (
                            <th
                              key={heading}
                              style={{
                                padding: "12px 10px",
                                fontSize: 12,
                                opacity: 0.7,
                                borderBottom:
                                  "1px solid rgba(255,255,255,0.1)",
                              }}
                            >
                              {heading}
                            </th>
                          ))}
                        </tr>
                      </thead>

                      <tbody>
                        {history.slice(0, 8).map((record, index) => (
                          <tr key={record["Detection ID"] || index}>
                            <td style={tableCellStyle}>
                              {record["Code Type"]}
                            </td>

                            <td
                              style={{
                                ...tableCellStyle,
                                maxWidth: 260,
                                overflow: "hidden",
                                textOverflow: "ellipsis",
                                whiteSpace: "nowrap",
                              }}
                              title={record["Decoded Data"]}
                            >
                              {record["Decoded Data"]}
                            </td>

                            <td style={tableCellStyle}>
                              {record.Date}
                            </td>

                            <td style={tableCellStyle}>
                              {record.Time}
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                )}

                <p
                  style={{
                    padding: "10px 0 0",
                    fontSize: 12,
                    opacity: 0.6,
                  }}
                >
                  {lastUpdated
                    ? `Last updated: ${lastUpdated.toLocaleTimeString()}`
                    : "Waiting for backend data"}
                </p>
              </section>

              <footer className="footer">
                <span>
                  SCAN<span className="footer-accent">IQ</span>{" "}
                  INTELLIGENT SCANNER
                </span>

                <span>Built for precision · Powered by AI</span>
              </footer>
            </>
          )}
        </div>
      </section>
    </main>
  );
}

const tableCellStyle = {
  padding: "13px 10px",
  fontSize: 13,
  borderBottom: "1px solid rgba(255,255,255,0.07)",
};

function StatCard({ icon, label, value, note, color }) {
  return (
    <motion.div
      className="stat-card"
      whileHover={{ y: -5 }}
      transition={{ duration: 0.2 }}
    >
      <div className={`stat-icon ${color}`}>{icon}</div>
      <p>{label}</p>
      <h3>{value}</h3>
      <small>{note}</small>
    </motion.div>
  );
}

function ModuleCard({ icon, title, description, onClick }) {
  return (
    <button className="module-card" onClick={onClick}>
      <div className="module-icon">{icon}</div>

      <div>
        <h4>{title}</h4>
        <p>{description}</p>
      </div>

      <ArrowUpRight size={18} className="module-arrow" />
    </button>
  );
}

function ServiceRow({
  icon,
  title,
  subtitle,
  online = true,
}) {
  return (
    <div className="service-row">
      <div className="service-icon">{icon}</div>

      <div className="service-info">
        <strong>{title}</strong>
        <small>{subtitle}</small>
      </div>

      <span
        className="service-status"
        style={{
          color: online ? undefined : "#f05b68",
        }}
      >
        {online ? "READY" : "OFFLINE"}
      </span>
    </div>
  );
}

export default App;
