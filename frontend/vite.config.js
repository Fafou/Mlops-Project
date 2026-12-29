import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// En développement, /api est redirigé vers l'API FastAPI (comme le fait nginx en production).
export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://127.0.0.1:8000",
        rewrite: (path) => path.replace(/^\/api/, ""),
      },
    },
  },
});
