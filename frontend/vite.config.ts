import { tanstackRouter } from "@tanstack/router-plugin/vite";
import react from "@vitejs/plugin-react-swc";
import { loadEnv } from "vite";
import { defineConfig } from "vitest/config";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, "..", "FRONTEND_");
  return {
    envDir: "..",
    envPrefix: "FRONTEND_",
    server: {
      port: Number(env.FRONTEND_PORT),
      // docker-compose.dev.yml sets this for Windows-based development.
      watch: { usePolling: process.env.WATCHFILES_FORCE_POLLING === "true" },
    },
    plugins: [
      // Generates src/routeTree.gen.ts. Tests leave it out: it rewrites the
      // route files, which hides their coverage.
      ...(mode === "test" ? [] : [tanstackRouter({ target: "react" })]),
      react(),
    ],
    test: {
      environment: "jsdom",
      coverage: {
        include: ["src/**"],
        reporter: ["text"],
        thresholds: { lines: 90, branches: 90, functions: 90, statements: 90 },
      },
    },
  };
});
