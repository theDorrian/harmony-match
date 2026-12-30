import "@fontsource-variable/manrope";
import "@fontsource/lora/400.css";
import "@fontsource/lora/400-italic.css";
import "./globals.css";
export const metadata = {
  title: "Harmony · Compatibility",
  robots: { index: false, follow: false },
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
