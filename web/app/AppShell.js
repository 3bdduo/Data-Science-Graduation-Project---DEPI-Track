"use client";
import { useEffect, useState } from "react";

function NavIcon({ id }) {
  const props = {
    width: 18,
    height: 18,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 1.85,
    strokeLinecap: "round",
    strokeLinejoin: "round",
    "aria-hidden": true,
  };

  switch (id) {
    case "predict":
      return (
        <svg {...props}>
          <circle cx="12" cy="12" r="9" />
          <circle cx="12" cy="12" r="4" />
          <line x1="12" y1="2" x2="12" y2="5" />
          <line x1="12" y1="19" x2="12" y2="22" />
          <line x1="2" y1="12" x2="5" y2="12" />
          <line x1="19" y1="12" x2="22" y2="12" />
        </svg>
      );
    case "batch":
      return (
        <svg {...props}>
          <rect x="3" y="4" width="18" height="16" rx="2" />
          <line x1="3" y1="10" x2="21" y2="10" />
          <line x1="9" y1="10" x2="9" y2="20" />
        </svg>
      );
    case "segments":
      return (
        <svg {...props}>
          <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2" />
          <circle cx="9" cy="7" r="4" />
          <path d="M22 21v-2a4 4 0 0 0-3-3.87" />
          <path d="M16 3.13a4 4 0 0 1 0 7.75" />
        </svg>
      );
    case "actions":
      return (
        <svg {...props}>
          <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
        </svg>
      );
    default:
      return (
        <svg {...props}>
          <circle cx="12" cy="12" r="9" />
          <line x1="12" y1="16" x2="12" y2="12" />
          <line x1="12" y1="8" x2="12.01" y2="8" />
        </svg>
      );
  }
}

const NAV_ITEMS = [
  { id: "predict", label: "Predict" },
  { id: "batch", label: "Batch Scoring" },
  { id: "segments", label: "Segments" },
  { id: "actions", label: "Actions" },
  { id: "about", label: "About Model" },
];

export default function AppShell({ children }) {
  const [theme, setTheme] = useState("light");
  const [active, setActive] = useState("predict");
  const [collapsed, setCollapsed] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    try {
      const current = document.documentElement.getAttribute("data-theme");
      const saved = localStorage.getItem("theme");
      const initial = current || saved || "light";
      setTheme(initial);
      document.documentElement.setAttribute("data-theme", initial);
    } catch {}
  }, []);

  useEffect(() => {
    const mq = window.matchMedia("(min-width: 861px)");
    const onResize = () => {
      if (mq.matches) setMobileOpen(false);
    };
    mq.addEventListener("change", onResize);
    return () => mq.removeEventListener("change", onResize);
  }, []);

  useEffect(() => {
    const ids = NAV_ITEMS.map((item) => item.id);
    const elements = ids.map((id) => document.getElementById(id)).filter(Boolean);
    if (!elements.length) return;

    const observer = new IntersectionObserver(
      (entries) => {
        const visible = entries
          .filter((e) => e.isIntersecting)
          .sort((a, b) => b.intersectionRatio - a.intersectionRatio);
        if (visible[0]?.target?.id) {
          setActive(visible[0].target.id);
        }
      },
      { rootMargin: "-20% 0px -55% 0px", threshold: [0.1, 0.35, 0.6] }
    );

    elements.forEach((el) => observer.observe(el));
    return () => observer.disconnect();
  }, []);

  const toggleTheme = () => {
    const next = theme === "dark" ? "light" : "dark";
    setTheme(next);
    document.documentElement.setAttribute("data-theme", next);
    try {
      localStorage.setItem("theme", next);
    } catch {}
  };

  const layoutClass = [
    "app-layout",
    collapsed ? "sidebar-collapsed" : "",
    mobileOpen ? "sidebar-open" : "",
  ]
    .filter(Boolean)
    .join(" ");

  return (
    <>
      <button
        type="button"
        className="hamburger"
        onClick={() => setMobileOpen((prev) => !prev)}
        aria-label={mobileOpen ? "Close navigation" : "Open navigation"}
      >
        {mobileOpen ? (
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round">
            <line x1="18" y1="6" x2="6" y2="18" />
            <line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        ) : (
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round">
            <line x1="4" y1="7" x2="20" y2="7" />
            <line x1="4" y1="12" x2="20" y2="12" />
            <line x1="4" y1="17" x2="20" y2="17" />
          </svg>
        )}
      </button>

      {mobileOpen && (
        <div className="sb-overlay" onClick={() => setMobileOpen(false)} />
      )}

      <div className={layoutClass}>
        <aside className="sidebar" aria-label="Sidebar Navigation">
          <button
            type="button"
            className="sb-collapse-btn"
            onClick={() => setCollapsed((prev) => !prev)}
            aria-label={collapsed ? "Expand sidebar" : "Collapse sidebar"}
            title={collapsed ? "Expand sidebar" : "Collapse sidebar"}
          >
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.6" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="15 18 9 12 15 6" />
            </svg>
          </button>

          <div className="sb-inner">
            <div className="sb-head">
              <div className="sb-emblem" aria-hidden="true">
                <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.9" strokeLinecap="round" strokeLinejoin="round">
                  <circle cx="7.5" cy="8.5" r="2.5" />
                  <circle cx="16.5" cy="7.5" r="2.5" />
                  <circle cx="12" cy="16.5" r="2.5" />
                  <line x1="9.7" y1="9.7" x2="14.2" y2="8.2" />
                  <line x1="8.7" y1="10.7" x2="10.8" y2="14.3" />
                  <line x1="15.3" y1="9.8" x2="13.2" y2="14.3" />
                </svg>
              </div>
              <div className="sb-brand-title">Customer Segmentation</div>
              <div className="sb-brand-sub">K-Means Analytics</div>
              <div className="sb-pill-badge">
                <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z" />
                </svg>
                <span>DEPI · Data Science</span>
              </div>
            </div>

            <nav className="sb-nav">
              {NAV_ITEMS.map(({ id, label }) => (
                <a
                  key={id}
                  href={`#${id}`}
                  title={collapsed ? label : undefined}
                  className={`sb-link ${active === id ? "active" : ""}`}
                  onClick={() => {
                    setActive(id);
                    setMobileOpen(false);
                  }}
                >
                  <span className="sb-link-icon">
                    <NavIcon id={id} />
                  </span>
                  <span className="sb-link-label">{label}</span>
                </a>
              ))}
            </nav>

            <div className="sb-bottom">
              <div className="sb-theme-row">
                <span className="sb-theme-text">Theme</span>
                <button
                  type="button"
                  className="sky-toggle"
                  onClick={toggleTheme}
                  aria-label={theme === "dark" ? "Switch to light mode" : "Switch to dark mode"}
                  aria-pressed={theme === "dark"}
                  title={theme === "dark" ? "Switch to Light Mode" : "Switch to Dark Mode"}
                >
                  <span className="sky-clouds" aria-hidden="true">
                    <span className="sky-cloud-1" />
                    <span className="sky-cloud-2" />
                  </span>
                  <span className="sky-stars" aria-hidden="true">
                    <span className="sky-star s1" />
                    <span className="sky-star s2" />
                    <span className="sky-star s3" />
                    <span className="sky-star s4" />
                  </span>
                  <span className="sky-orb" aria-hidden="true" />
                </button>
              </div>
            </div>
          </div>
        </aside>

        <main className="main-content">{children}</main>
      </div>
    </>
  );
}
