import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// strictPort: the API only allows http://localhost:5173 (CORS).
// If 5173 is busy, fail loudly instead of silently moving to 5174.
export default defineConfig({
  plugins: [react()],
  server: { port: 5173, strictPort: true },
  preview: { port: 5173, strictPort: true },
});
