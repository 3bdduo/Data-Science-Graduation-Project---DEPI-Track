# Customer Segmentation Web (Next.js)

Website with the K-Means segmentation model built in (no backend needed).

```
npm install
npm run dev      # http://localhost:3000
npm run build && npm start
```

Deploy on Vercel: import the repository, set **Root Directory** to this folder, keep the Next.js preset, Deploy.

The model numbers are in `lib/model.js` (copied from `models/segment_model.json` and `reports/segment_profiles.csv`).
