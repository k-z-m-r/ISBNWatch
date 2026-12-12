import { tanstackRouter } from "@tanstack/router-plugin/vite";
import react from "@vitejs/plugin-react-swc";
import { defineConfig, loadEnv } from "vite";

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, "..", "FRONTEND_");
  return {
    envDir: "..",
    envPrefix: "FRONTEND_",
    server: { port: Number(env.FRONTEND_PORT) },
    plugins: [tanstackRouter({ target: "react" }), react()],
  };
});
