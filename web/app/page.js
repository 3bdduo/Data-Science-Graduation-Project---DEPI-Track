"use client";
import { useState, useEffect, useRef } from "react";
import { N, C, P, A, predict, valid, f } from "../lib/model";

/* Badge */
const Badge = ({ k, children }) => (
  <span className="badge" style={{ background: C[k] }}>
    {children}
  </span>
);

function SectionHeading({ title, subtitle }) {
  return (
    <div className="sec-head">
      <h2>{title}</h2>
      {subtitle && <p className="sec-sub">{subtitle}</p>}
    </div>
  );
}

/* Animated counter */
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

/* Animated progress bar */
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

/* Smooth scroll-reveal */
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
  ["r", "Recency: days since last purchase", 200],
  ["v", "Visits: number of baskets", 400],
  ["s", "Total spend", 12000],
];

/* PREDICT SECTION */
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
        title="Try the Model"
        subtitle="Adjust shopper metrics or pick a segment benchmark to preview live predictions"
      />

      <div className="g g2">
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

        {p && (
          <div className="card sc" style={{ borderLeftColor: C[p.k] }}>
            <Badge k={p.k}>Segment {p.k}</Badge>
            <div className="big" style={{ color: C[p.k], marginTop: 12 }}>
              {N[p.k]}
            </div>
            <p className="mut" style={{ marginBottom: 16 }}>
              {p.b < 0.15 ? (
                <span className="border-alert">Close to the border with</span>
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
              <b style={{ display: "block", marginBottom: 2 }}>Suggested action</b>
              <span>{A[p.k][0]}</span>
            </div>
          </div>
        )}
      </div>
    </section>
  );
}

/* BATCH SECTION */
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
            Score customers
          </button>

          <label className="btn-file">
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
            {copied ? "Copied to clipboard" : "Copy results as CSV"}
          </button>
        </div>

        {res && (
          <div style={{ marginTop: 16 }}>
            {res.ok.length ? (
              <>
                <p style={{ marginBottom: 12 }}>
                  <b>{res.ok.length} customers scored</b>
                  {res.bad ? ` (${res.bad} rows skipped: values out of range)` : ""} |{" "}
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
                              {x.k}: {N[x.k]}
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

/* SEGMENTS SECTION */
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

/* ACTIONS SECTION */
function Actions() {
  const [ref, vis] = useFadeIn();
  return (
    <section id="actions" ref={ref} style={fadeStyle(vis, 0.04)}>
      <SectionHeading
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
        Campaigns showed no measurable lift in this data, so future campaigns should keep a random holdout group in every segment.
      </div>
    </section>
  );
}

/* ABOUT SECTION */
function About() {
  const [ref, vis] = useFadeIn();
  return (
    <section id="about" ref={ref} style={fadeStyle(vis, 0.04)}>
      <SectionHeading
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
            <li>2,500 households from the Dunnhumby retail dataset: three features, four clusters.</li>
            <li>
              Silhouette score <b style={{ color: "var(--ac)" }}>0.32</b>: segments are useful but neighbors overlap, mostly segments 1 and 2.
            </li>
            <li>Demographics do not separate the segments, so targeting should use behavior.</li>
          </ul>
        </div>
      </div>
    </section>
  );
}

/* HOME ROOT */
export default function Home() {
  return (
    <div className="w">
      <header>
        <div className="hero-frame">
          <div className="hero-pattern" aria-hidden="true" />
          <div className="hero-glow" aria-hidden="true" />
          <div className="hero-content">
            <div className="hero-eyebrow">K-Means Behavioral Clustering</div>
            <h1 className="hero-title">
              Customer <span>Segmentation Model</span>
            </h1>
            <p className="hero-desc">
              A K-Means model that places a shopper in one of <b>four behavioral segments</b> from
              three numbers: <b>recency</b>, <b>visits</b> and <b>total spend</b>. The model runs
              entirely in your browser, so nothing is sent anywhere.
            </p>
            <div className="hero-meta">
              <div className="hero-pill">Runs entirely in browser</div>
              <div className="hero-pill">Instant client-side scoring</div>
              <div className="hero-pill">2,500 Dunnhumby households</div>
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
        Customer Segmentation | <strong>DEPI Data Science Track</strong> | Graduation Project
      </footer>
    </div>
  );
}
