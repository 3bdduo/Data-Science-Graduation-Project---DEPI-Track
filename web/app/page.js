"use client";
import { useState, useEffect, useRef } from "react";
import { N, C, P, A, predict, valid, f } from "../lib/model";

/* ══ Badge ══ */
const Badge = ({ k, children }) => (
  <span className="badge" style={{ background: C[k] }}>
    {children}
  </span>
);

/* ══ Clean Outline Icons (no emojis) ══ */
function SectionIcon({ name }) {
  const props = {
    width: 19,
    height: 19,
    viewBox: "0 0 24 24",
    fill: "none",
    stroke: "currentColor",
    strokeWidth: 1.9,
    strokeLinecap: "round",
    strokeLinejoin: "round",
    "aria-hidden": true,
  };

  switch (name) {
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

function SectionHeading({ icon, title, subtitle }) {
  return (
    <div className="sec-head">
      <div className="sec-icon">
        <SectionIcon name={icon} />
      </div>
      <div>
        <h2>{title}</h2>
        {subtitle && <p className="sec-sub">{subtitle}</p>}
      </div>
    </div>
  );
}

/* ══ Animated counter ══ */
function AnimNum({ value, decimals = 0 }) {
  const [display, setDisplay] = useState(Number(value));
  const prevRef = useRef(Number(value));
  const rafRef = useRef(null);

  useEffect(() => {
    const startVal = prevRef.current;
    const target = Number(value);
    const start = performance.now();
    const dur = 520;

    const tick = (now) => {
      const progress = Math.min((now - start) / dur, 1);
      const ease = 1 - Math.pow(1 - progress, 3);
      const current = startVal + (target - startVal) * ease;
      setDisplay(current);
      if (progress < 1) {
        rafRef.current = requestAnimationFrame(tick);
      } else {
        prevRef.current = target;
        setDisplay(target);
      }
    };

    rafRef.current = requestAnimationFrame(tick);
    return () => cancelAnimationFrame(rafRef.current);
  }, [value]);

  return <>{f(display, decimals)}</>;
}

/* ══ Animated progress bar ══ */
function AnimBar({ pct, color, delay = 0 }) {
  const [w, setW] = useState(0);
  useEffect(() => {
    const t = setTimeout(() => setW(Math.max(4, Math.min(100, pct))), delay + 60);
    return () => clearTimeout(t);
  }, [pct, delay]);

  return (
    <div className="bar">
      <i
        style={{
          width: `${w}%`,
          background: color,
          transition: `width 0.72s cubic-bezier(0.22,1,0.36,1) ${delay}ms`,
        }}
      />
    </div>
  );
}

/* ══ Smooth scroll-reveal ══ */
function useFadeIn(delay = 0) {
  const ref = useRef(null);
  const [vis, setVis] = useState(false);

  useEffect(() => {
    const obs = new IntersectionObserver(
      ([entry]) => {
        if (entry.isIntersecting) {
          setVis(true);
          obs.disconnect();
        }
      },
      { threshold: 0.01 }
    );
    if (ref.current) obs.observe(ref.current);
    return () => obs.disconnect();
  }, []);

  return [ref, vis, delay];
}

const fadeStyle = (vis, delay = 0) => ({
  opacity: vis ? 1 : 0,
  transform: vis ? "none" : "translateY(22px)",
  transition: `opacity 0.58s cubic-bezier(0.22,1,0.36,1) ${delay}s, transform 0.58s cubic-bezier(0.22,1,0.36,1) ${delay}s`,
});

const FIELDS = [
  ["r", "Recency — days since last purchase", 200],
  ["v", "Visits — number of baskets", 400],
  ["s", "Total spend ($)", 12000],
];

/* ══════════════════════════════════════
   PREDICT SECTION
══════════════════════════════════════ */
function Predict() {
  const [v, setV] = useState({ r: "3", v: "120", s: "3500" });
  const [ref, vis] = useFadeIn();
  const [r, vi, s] = [v.r, v.v, v.s].map(parseFloat);
  const err = valid(r, vi, s);
  const p = err ? null : predict(r, vi, s);
  const q = p && P[p.k];
  const mx = p && Math.max(...p.d);

  return (
    <section id="predict" ref={ref} style={fadeStyle(vis)}>
      <SectionHeading
        icon="predict"
        title="Try the Model"
        subtitle="Adjust shopper metrics or pick a segment benchmark to preview live predictions"
      />

      <div className="g g2">
        {/* Input panel */}
        <div className="card">
          <div className="note" style={{ marginBottom: 10 }}>
            Start from a typical customer of each segment:
          </div>
          <div className="pre">
            {P.map((x, i) => {
              const isPresetActive =
                Number(v.r) === x.ex[0] &&
                Number(v.v) === x.ex[1] &&
                Number(v.s) === x.ex[2];
              return (
                <button
                  type="button"
                  key={i}
                  className={`preset-btn ${isPresetActive ? "is-active" : ""}`}
                  style={{ borderColor: isPresetActive ? C[i] : undefined }}
                  onClick={() =>
                    setV({ r: String(x.ex[0]), v: String(x.ex[1]), s: String(x.ex[2]) })
                  }
                >
                  <span className="seg-dot" style={{ background: C[i] }} />
                  {N[i]}
                </button>
              );
            })}
          </div>

          {FIELDS.map(([k, label, max]) => (
            <div className="field-group" key={k}>
              <label className="field-label" htmlFor={k}>
                <span>{label}</span>
                <span className="field-val">{f(v[k])}</span>
              </label>
              <input
                type="range"
                min={k === "v" || k === "s" ? 1 : 0}
                max={max}
                value={Math.min(parseFloat(v[k]) || 0, max)}
                onChange={(e) => setV({ ...v, [k]: e.target.value })}
              />
              <input
                id={k}
                type="number"
                value={v[k]}
                onChange={(e) => setV({ ...v, [k]: e.target.value })}
              />
            </div>
          ))}
          {err && (
            <p className="note" style={{ marginTop: 12, color: "var(--c1)", fontWeight: 600 }}>
              {err}
            </p>
          )}
        </div>

        {/* Result panel */}
        {p && (
          <div className="card sc" style={{ borderLeftColor: C[p.k] }}>
            <Badge k={p.k}>Segment {p.k}</Badge>
            <div className="big" style={{ color: C[p.k], marginTop: 12 }}>
              {N[p.k]}
            </div>
            <p className="mut" style={{ marginBottom: 16 }}>
              {p.b < 0.15 ? (
                <span className="border-alert">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                    <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z" />
                    <line x1="12" y1="9" x2="12" y2="13" />
                    <line x1="12" y1="17" x2="12.01" y2="17" />
                  </svg>
                  Close to border with
                </span>
              ) : (
                "Second closest:"
              )}{" "}
              <b>{N[p.k2]}</b>. Border distance{" "}
              <b style={{ color: "var(--ac)" }}>{f(p.b, 2)}</b>
            </p>

            <div className="g g3" style={{ margin: "14px 0" }}>
              <div className="kpi-box kpi">
                <b style={{ color: C[p.k] }}>
                  <AnimNum value={q.pc} decimals={1} />%
                </b>
                <span>of customers</span>
              </div>
              <div className="kpi-box kpi">
                <b style={{ color: C[p.k] }}>
                  <AnimNum value={q.ps} decimals={1} />%
                </b>
                <span>of spend</span>
              </div>
              <div className="kpi-box kpi">
                <b style={{ color: C[p.k] }}>
                  <AnimNum value={q.vis} />
                </b>
                <span>typical visits</span>
              </div>
            </div>

            <div className="card-title" style={{ marginTop: 18 }}>
              Closeness to each segment
            </div>
            {p.d.map((x, i) => (
              <div key={i} style={{ marginBottom: 4 }}>
                <div className="row">
                  <span style={{ color: C[i], fontWeight: 600 }}>
                    {i}: {N[i]}
                  </span>
                  <span className="note">{f(x, 2)}</span>
                </div>
                <AnimBar pct={100 - (x / mx) * 85} color={C[i]} delay={i * 75} />
              </div>
            ))}

            <div className="callout" style={{ marginTop: 14 }}>
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <polyline points="9 18 15 12 9 6" />
              </svg>
              <div>
                <b style={{ display: "block", marginBottom: 2 }}>Suggested action</b>
                <span>{A[p.k][0]}</span>
              </div>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}

/* ══════════════════════════════════════
   BATCH SECTION
══════════════════════════════════════ */
function Batch() {
  const [text, setText] = useState("");
  const [res, setRes] = useState(null);
  const [copied, setCopied] = useState(false);
  const [ref, vis] = useFadeIn();

  const run = (t) => {
    const rows = t
      .split(/\r?\n/)
      .map((l) => l.split(/[,;\t]/).map((c) => c.trim()))
      .filter((c) => c.length >= 3 && c[0] !== "");
    const ok = [];
    let bad = 0;
    rows.forEach((c) => {
      const [r, v, s] = c.map(parseFloat);
      if ([r, v, s].some(isNaN)) return;
      if (valid(r, v, s)) {
        bad++;
        return;
      }
      ok.push({ r, v, s, ...predict(r, v, s) });
    });
    setRes({ ok, bad });
  };

  const copy = async () => {
    if (!res) return;
    const csv = [
      "recency,visits,spend,segment,segment_name,border_distance",
      ...res.ok.map((x) =>
        [x.r, x.v, x.s, x.k, `"${N[x.k]}"`, x.b.toFixed(3)].join(",")
      ),
    ].join("\n");
    try {
      await navigator.clipboard.writeText(csv);
      setCopied(true);
      setTimeout(() => setCopied(false), 2500);
    } catch {
      setText(csv);
    }
  };

  const cnt = [0, 1, 2, 3].map((i) =>
    res ? res.ok.filter((x) => x.k === i).length : 0
  );

  return (
    <section id="batch" ref={ref} style={fadeStyle(vis, 0.04)}>
      <SectionHeading
        icon="batch"
        title="Score Many Customers at Once"
        subtitle="Paste CSV rows or upload a file to classify multiple shoppers locally"
      />

      <div className="card">
        <p className="mut">
          Paste rows as <code>recency,visits,spend</code> (one per line) or upload a CSV file with those three columns.
        </p>
        <textarea
          rows={5}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder={"3,120,3500\n22,66,1858\n50,15,279"}
        />
        <div className="pre" style={{ marginTop: 12 }}>
          <button type="button" className="p" onClick={() => run(text)}>
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <polygon points="5 3 19 12 5 21 5 3" />
            </svg>
            Score customers
          </button>

          <label className="btn-file">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="17 8 12 3 7 8" />
              <line x1="12" y1="3" x2="12" y2="15" />
            </svg>
            Upload CSV
            <input
              type="file"
              accept=".csv,text/csv"
              onChange={(e) => {
                const fi = e.target.files[0];
                if (fi)
                  fi.text().then((t) => {
                    setText(t);
                    run(t);
                  });
              }}
            />
          </label>

          <button
            type="button"
            onClick={copy}
            style={copied ? { borderColor: "var(--ac)", color: "var(--ac)" } : {}}
          >
            {copied ? (
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.4" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <polyline points="20 6 9 17 4 12" />
              </svg>
            ) : (
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                <rect x="9" y="9" width="13" height="13" rx="2" ry="2" />
                <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
              </svg>
            )}
            {copied ? "Copied to clipboard" : "Copy results as CSV"}
          </button>
        </div>

        {res && (
          <div style={{ marginTop: 16 }}>
            {res.ok.length ? (
              <>
                <p style={{ marginBottom: 12 }}>
                  <b>{res.ok.length} customers scored</b>
                  {res.bad ? ` (${res.bad} rows skipped: values out of range)` : ""} ·{" "}
                  {cnt.map((n, i) => (
                    <span key={i} style={{ color: C[i], fontWeight: 600, marginRight: 10 }}>
                      {N[i]}: {n}
                    </span>
                  ))}
                </p>
                <div className="ov">
                  <table>
                    <thead>
                      <tr>
                        <th>Recency</th>
                        <th>Visits</th>
                        <th>Spend</th>
                        <th>Segment</th>
                        <th>Border dist.</th>
                      </tr>
                    </thead>
                    <tbody>
                      {res.ok.map((x, i) => (
                        <tr key={i}>
                          <td>{f(x.r)}</td>
                          <td>{f(x.v)}</td>
                          <td>{f(x.s, 2)}</td>
                          <td>
                            <Badge k={x.k}>
                              {x.k} — {N[x.k]}
                            </Badge>
                          </td>
                          <td>{f(x.b, 2)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            ) : (
              <p className="mut">No valid rows found. Use three numbers per line.</p>
            )}
          </div>
        )}
      </div>
    </section>
  );
}

/* ══════════════════════════════════════
   SEGMENTS SECTION
══════════════════════════════════════ */
const METRICS = [
  ["Customers", "n"],
  ["Median recency (days)", "rec"],
  ["Median visits", "vis"],
  ["Median spend", "sp"],
  ["Basket value", "bk"],
  ["Items per basket", "it"],
  ["Visits per week", "wk"],
  ["Coupon users (%)", "cp"],
  ["Never targeted (%)", "nt"],
  ["Spend change, last 13 vs prior 13 wks (%)", "ch"],
  ["No purchase in last 13 weeks (%)", "nb"],
];

function Segments() {
  const [ref, vis] = useFadeIn();
  return (
    <section id="segments" ref={ref} style={fadeStyle(vis, 0.04)}>
      <SectionHeading
        icon="segments"
        title="The Four Segments"
        subtitle="Customer share, spend share, and behavioral profile across 2,500 households"
      />

      <div className="g g4">
        {P.map((q, i) => (
          <div className="card" key={i} style={{ borderTop: `4px solid ${C[i]}` }}>
            <b style={{ color: C[i], fontSize: 14 }}>{N[i]}</b>
            <div className="big">
              <AnimNum value={q.pc} decimals={1} />%
            </div>
            <span className="note">of customers</span>
            <AnimBar pct={q.pc} color={C[i]} delay={i * 90} />
            <div className="big" style={{ fontSize: 20 }}>
              <AnimNum value={q.ps} decimals={1} />%
            </div>
            <span className="note">of spend</span>
            <AnimBar pct={q.ps} color={C[i]} delay={i * 90 + 50} />
          </div>
        ))}
      </div>

      <div className="card" style={{ marginTop: 18, padding: 0 }}>
        <div className="ov" style={{ border: "none" }}>
          <table>
            <thead>
              <tr>
                <th>Metric</th>
                {N.map((n, i) => (
                  <th key={i} style={{ color: C[i] }}>
                    {i}: {n}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {METRICS.map(([label, key]) => (
                <tr key={key}>
                  <td style={{ fontWeight: 500 }}>{label}</td>
                  {P.map((q, i) => (
                    <td key={i}>{f(q[key], 1)}</td>
                  ))}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
}

/* ══════════════════════════════════════
   ACTIONS SECTION
══════════════════════════════════════ */
function Actions() {
  const [ref, vis] = useFadeIn();
  return (
    <section id="actions" ref={ref} style={fadeStyle(vis, 0.04)}>
      <SectionHeading
        icon="actions"
        title="What to Do with Each Segment"
        subtitle="Targeted campaign recommendations tailored to each cluster profile"
      />

      <div className="g g2">
        {A.map((a, i) => (
          <div className="card" key={i} style={{ borderTop: `4px solid ${C[i]}` }}>
            <b style={{ color: C[i], display: "block", marginBottom: 8, fontSize: 15 }}>
              {i}: {N[i]}
            </b>
            <ul>
              {a.map((x, j) => (
                <li key={j}>{x}</li>
              ))}
            </ul>
          </div>
        ))}
      </div>

      <div className="callout">
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
          <circle cx="12" cy="12" r="10" />
          <line x1="12" y1="16" x2="12" y2="12" />
          <line x1="12" y1="8" x2="12.01" y2="8" />
        </svg>
        <span>
          Campaigns showed no measurable lift in this data — keep a random holdout group in every segment.
        </span>
      </div>
    </section>
  );
}

/* ══════════════════════════════════════
   ABOUT SECTION
══════════════════════════════════════ */
function About() {
  const [ref, vis] = useFadeIn();
  return (
    <section id="about" ref={ref} style={fadeStyle(vis, 0.04)}>
      <SectionHeading
        icon="about"
        title="About the Model"
        subtitle="Methodology, preprocessing pipeline, and evaluation notes"
      />

      <div className="g g2">
        <div className="card">
          <div className="card-title">How a prediction works</div>
          <ul>
            <li>
              Take the log of each input <code>log1p</code>, then standardize with training mean and scale.
            </li>
            <li>Measure Euclidean distance to the four K-Means centers.</li>
            <li>
              The closest center is the segment; the gap to the second closest tells you how near the border the customer is.
            </li>
          </ul>
        </div>
        <div className="card">
          <div className="card-title">Training data and quality</div>
          <ul>
            <li>2,500 households from the Dunnhumby retail dataset — three features, four clusters.</li>
            <li>
              Silhouette score <b style={{ color: "var(--ac)" }}>0.32</b>: segments are useful but neighbors overlap, mostly segments 1 and 2.
            </li>
            <li>Demographics do not separate the segments — targeting should use behavior.</li>
          </ul>
        </div>
      </div>
    </section>
  );
}

/* ══════════════════════════════════════
   HOME ROOT
══════════════════════════════════════ */
export default function Home() {
  return (
    <div className="w">
      <header>
        <div className="hero-frame">
          <div className="hero-pattern" aria-hidden="true" />
          <div className="hero-glow" aria-hidden="true" />
          <div className="hero-content">
            <div className="hero-eyebrow">
              <span className="hero-dot" aria-hidden="true" />
              K-Means Behavioral Clustering
            </div>
            <h1 className="hero-title">
              Customer <span>Segmentation Model</span>
            </h1>
            <p className="hero-desc">
              A K-Means model that places a shopper in one of <b>four behavioral segments</b> from
              three numbers: <b>recency</b>, <b>visits</b> and <b>total spend</b>. The model runs
              entirely in your browser — nothing is sent anywhere.
            </p>
            <div className="hero-meta">
              <div className="hero-pill">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
                  <path d="M7 11V7a5 5 0 0 1 10 0v4" />
                </svg>
                Runs entirely in browser
              </div>
              <div className="hero-pill">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
                </svg>
                Instant client-side scoring
              </div>
              <div className="hero-pill">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
                  <ellipse cx="12" cy="5" rx="9" ry="3" />
                  <path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3" />
                  <path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5" />
                </svg>
                2,500 Dunnhumby households
              </div>
            </div>
          </div>
        </div>
      </header>

      <Predict />
      <Batch />
      <Segments />
      <Actions />
      <About />

      <footer>
        Customer Segmentation · <strong>DEPI Data Science Track</strong> · Graduation Project
      </footer>
    </div>
  );
}
