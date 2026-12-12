import { tanstackRouter } from "@tanstack/router-plugin/vite";
import react from "@vitejs/plugin-react-swc";
import { defineConfig } from "vite";

export default defineConfig({
  envDir: "..",
  envPrefix: "FRONTEND_",
  plugins: [tanstackRouter({ target: "react" }), react()],
});
