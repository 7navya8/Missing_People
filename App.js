// src/App.js
import React from "react";
import { Routes, Route, Link, useNavigate, Navigate } from "react-router-dom";
import UploadMissing from "./pages/UploadMissing";
import ListMissing from "./pages/ListMissing";
import Login from "./components/Login";
import AlertsPage from "./pages/AlertsPage";
import AlertListener from "./components/AlertListener";


function Home() {
  const nav = useNavigate();
  return (
    <div
      style={{
        minHeight: "100vh",
        backgroundImage: "url('/vidhana.jpg')",
        backgroundSize: "cover",
        backgroundPosition: "center",
        color: "#fff",
        display: "flex",
        flexDirection: "column",
        justifyContent: "center",
        alignItems: "center",
        textAlign: "center",
        padding: "80px 20px",
        position: "relative",
      }}
    >
      <div
        style={{
          position: "absolute",
          top: 0,
          left: 0,
          width: "100%",
          height: "100%",
          background: "rgba(0,0,0,0.55)",
          zIndex: 1,
        }}
      ></div>

      <div style={{ position: "relative", zIndex: 2, maxWidth: 850 }}>
        <img src="/emblem.png" alt="Karnataka Emblem" style={{ width: 100, marginBottom: 20 }} />
        <h1 style={{ fontSize: "42px", marginBottom: 16, fontWeight: "bold" }}>
          Missing Persons Search Portal
        </h1>
        <p style={{ opacity: 0.95, fontSize: "18px", marginBottom: 24 }}>
          Police can upload details and a photo. The system continuously watches CCTV feeds and alerts if a missing person is identified.
        </p>
        <button
          onClick={() => nav("/upload")}
          style={{
            padding: "14px 28px",
            borderRadius: 30,
            border: "none",
            fontSize: 18,
            fontWeight: "bold",
            background: "#d32f2f",
            color: "#fff",
            cursor: "pointer",
            marginRight: 12,
          }}
        >
          Upload Missing Person
        </button>
        <button
          onClick={() => nav("/list")}
          style={{
            padding: "14px 28px",
            borderRadius: 30,
            border: "none",
            fontSize: 18,
            fontWeight: "bold",
            background: "#1976d2",
            color: "#fff",
            cursor: "pointer",
          }}
        >
          View All Records
        </button>
      </div>
    </div>
  );
}

// simple guard
function RequireAuth({ children }) {
  const officer = localStorage.getItem("officerName");
  if (!officer) return <Navigate to="/login" replace />;
  return children;
}

export default function App() {
  const officer = localStorage.getItem("officerName");
  const nav = useNavigate();

  const handleLogout = () => {
    localStorage.removeItem("officerName");
    nav("/login");
  };

  return (
    <>
      {/* Navbar */}
      <div
        style={{
          display: "flex",
          justifyContent: "space-between",
          alignItems: "center",
          padding: "12px 24px",
          background: "#8b0000",
          color: "#fff",
          position: "sticky",
          top: 0,
          zIndex: 1000,
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: 12 }}>
          <img src="/emblem.png" alt="logo" style={{ width: 40 }} />
          <h2 style={{ margin: 0, fontSize: "20px" }}>
            Karnataka Police Portal
          </h2>
        </div>

        <div style={{ display: "flex", gap: 20, alignItems: "center" }}>
          <Link to="/" style={{ color: "#fff", textDecoration: "none" }}>Home</Link>
          <Link to="/upload" style={{ color: "#fff", textDecoration: "none" }}>Upload</Link>
          <Link to="/list" style={{ color: "#fff", textDecoration: "none" }}>Search</Link>
          <Link to="/alerts" style={{ color: "#fff", textDecoration: "none" }}>Alerts</Link>

          {officer ? (
            <div style={{ display: "flex", gap: 12, alignItems: "center" }}>
              <div style={{ fontSize: 14, opacity: 0.9 }}>Officer: <strong>{officer}</strong></div>
              <button onClick={handleLogout} style={{ padding: "6px 10px", borderRadius: 8, border: "none", background: "#fff", color: "#8b0000", cursor: "pointer" }}>Logout</button>
            </div>
          ) : (
            <Link to="/login" style={{ color: "#fff", textDecoration: "none" }}>Login</Link>
          )}
        </div>
      </div>

      {/* Routes */}
      <Routes>
        <Route path="/login" element={<Login />} />

        <Route path="/" element={
          <RequireAuth>
            <Home />
          </RequireAuth>
        } />

        <Route path="/upload" element={
          <RequireAuth>
            <UploadMissing />
          </RequireAuth>
        } />

        <Route path="/list" element={
          <RequireAuth>
            <ListMissing />
          </RequireAuth>
        } />

        <Route path="/alerts" element={
          <RequireAuth>
            <AlertsPage />
          </RequireAuth>
        } />

      </Routes>
      <AlertListener />

      {/* Footer */}
      <footer style={{
        background: "#111",
        color: "#ccc",
        textAlign: "center",
        padding: "16px",
        marginTop: "20px",
      }}>
        © {new Date().getFullYear()} Karnataka Police – Missing Persons Portal
      </footer>
    </>
  );
}
