import { tanstackRouter } from "@tanstack/router-plugin/vite";
import react from "@vitejs/plugin-react-swc";
import { defineConfig, loadEnv } from "vite";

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
    plugins: [tanstackRouter({ target: "react" }), react()],
  };
});
