import "./globals.css";
import AppShell from "./AppShell";

export const metadata = {
  title: "Customer Segmentation Model",
  description: "K-Means customer segmentation: predict the segment from recency, visits and spend.",
};

export default function RootLayout({ children }) {
  return (
    <html lang="en">
      <body>
        <AppShell>{children}</AppShell>
      </body>
    </html>
  );
}
