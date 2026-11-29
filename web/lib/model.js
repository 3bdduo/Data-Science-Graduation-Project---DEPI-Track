// K-Means model exported from models/segment_model.json (same numbers as the FastAPI service).
export const M = {
  mean: [2.104682900536594, 4.2061535750083845, 7.475274186877052],
  scale: [1.478038609663803, 0.9620849524282071, 1.135873920138115],
  centers: [
    [-0.7588923329, 0.9260601676, 0.8866337049],
    [0.6625702522, -0.0305747186, 0.1002617281],
    [-0.6078490841, -0.3465326438, -0.4162169533],
    [1.2892875488, -1.5083264152, -1.5553179536],
  ],
};
export const N = ["Loyal High-Value", "Mid-Value, Cooling", "Recent Low-Mid Value", "Lapsing Low-Value"];
export const C = ["var(--c0)", "var(--c1)", "var(--c2)", "var(--c3)"];
// Segment profiles from reports/segment_profiles.csv. ex = [recency, visits, spend] of a typical customer.
export const P = [
  { n: 887, pc: 35.5, ps: 67.4, rec: 2, vis: 146, sp: 4712, bk: 30, it: 13, wk: 1.58, cp: 37.2, nt: 2.6, ch: 7.3, nb: 0.2, ex: [2, 160, 5200.5] },
  { n: 688, pc: 27.5, ps: 21.5, rec: 18, vis: 65, sp: 2025, bk: 31.2, it: 14, wk: 0.72, cp: 11.6, nt: 30.2, ch: -8.1, nb: 5.8, ex: [22, 66, 1858.45] },
  { n: 515, pc: 20.6, ps: 8.9, rec: 3, vis: 49, sp: 1155, bk: 24.6, it: 10, wk: 0.54, cp: 4.7, nt: 57.7, ch: 27.9, nb: 2.1, ex: [2, 46, 1078.37] },
  { n: 410, pc: 16.4, ps: 2.2, rec: 53, vis: 16, sp: 320, bk: 20.6, it: 9, wk: 0.21, cp: 0, nt: 94.6, ch: 11.9, nb: 31.7, ex: [50, 15, 279.2] },
];
export const A = [
  ["Protect the segment: it holds 67.4% of spend.", "Flag a customer whose recency passes 8 days as an early warning.", "Prefer non-price benefits such as loyalty status, early access and service."],
  ["Retention is the priority: this is the only segment whose spend fell (-8.1%).", "Send a reminder when the gap since the last purchase passes 31 days.", "Test offers on meat and dinner items, and include the 30.2% never targeted."],
  ["Grow basket value rather than visit count: baskets are smaller than in segments 0 and 1.", "Try bundles and cross-sell on prepared food, salads and chicken.", "Add them to campaigns: spend is growing (+27.9%) and 57.7% were never reached."],
  ["Keep the cost low: one inexpensive win-back message to customers absent for more than 90 days.", "Use the segment as a low-cost test group to learn which message works.", "It is only 2.2% of spend, so a large budget is not justified."],
];
export const f = (x, d = 0) => Number(x).toLocaleString("en-US", { maximumFractionDigits: d });

export function predict(r, v, s) {
  const x = [r, v, s].map((a, i) => (Math.log(1 + a) - M.mean[i]) / M.scale[i]);
  const d = M.centers.map((c) => Math.sqrt(c.reduce((t, ci, i) => t + (x[i] - ci) ** 2, 0)));
  const o = d.map((_, i) => i).sort((a, b) => d[a] - d[b]);
  return { k: o[0], k2: o[1], d, b: (d[o[1]] - d[o[0]]) / (d[o[1]] + d[o[0]]) };
}
export function valid(r, v, s) {
  if (!(r >= 0 && r <= 3650)) return "Recency must be between 0 and 3650 days.";
  if (!(v >= 1 && v <= 100000)) return "Visits must be between 1 and 100,000.";
  if (!(s >= 0 && s <= 10000000)) return "Spend must be between 0 and 10,000,000.";
  return "";
}
