/** @file Settings for generating the API client in `src/client/` from the backend's OpenAPI schema. */

import { defineConfig } from "@hey-api/openapi-ts";
import { loadEnv } from "vite";

/** The root `.env`'s values. The backend serves its schema at `FRONTEND_API_URL` + `BACKEND_API_STR`. */
const env = loadEnv("", "..", ["FRONTEND_", "BACKEND_"]);

export default defineConfig({
  input: `${env.FRONTEND_API_URL}${env.BACKEND_API_STR}/openapi.json`,
  output: "./src/client",
  plugins: [
    { name: "@hey-api/client-axios", baseUrl: false, throwOnError: true },
    { name: "@hey-api/typescript", case: "preserve" },
    "@hey-api/schemas",
    {
      name: "@hey-api/sdk",
      operations: {
        strategy: "byTags",
        methods: "static",
        containerName: "{{name}}Service",
        // Drop the tag from operation IDs: `books-create_book` -> `create_book`.
        methodName: (name: string): string => name.replace(/^[^-]*-/, ""),
      },
    },
  ],
});
