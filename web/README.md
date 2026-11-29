Customer Segmentation Web (Next.js)
===================================

A small website with the segmentation model built in, so it needs no backend. It has five sections: Predict (segment for one customer), Batch Scoring, Segments (profiles), Actions (recommended action per segment) and About Model.

    npm install
    npm run dev      (http://localhost:3000)
    npm run build && npm start

To deploy on Vercel, import the repository, set Root Directory to the web folder, keep the Next.js preset and deploy.

The model numbers live in lib/model.js. They are copied from models/segment_model.json and reports/segment_profiles.csv, so if the clustering is run again they have to be updated by hand.
