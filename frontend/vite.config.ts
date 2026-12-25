import path from "node:path";
import { fileURLToPath } from "node:url";
import { defineConfig, loadEnv } from "vite";
import react from "@vitejs/plugin-react";

const rootDir = path.dirname(fileURLToPath(import.meta.url));
const cacheRoot = path.resolve(rootDir, "..", ".idp-cache");

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "");
  const target = env.VITE_API_BASE_URL || "http://127.0.0.1:8000";

  return {
    plugins: [react()],
    cacheDir: path.join(cacheRoot, "idp-vite"),
    server: {
      host: "127.0.0.1",
      port: 5173,
      proxy: {
        "/api-proxy": {
          target,
          changeOrigin: true,
          rewrite: (p) => p.replace(/^\/api-proxy/, ""),
        },
      },
    },
    preview: {
      host: "127.0.0.1",
      port: 4173,
    },
    build: {
      outDir: path.join(cacheRoot, "idp-frontend-dist"),
      emptyOutDir: true,
    },
  };
});
