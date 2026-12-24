/** @file Settings for generating the API client in `src/client/` from the backend's OpenAPI schema. */

import { defineConfig } from "@hey-api/openapi-ts";
import { loadEnv } from "vite";

/** The root `.env`'s backend values. */
const env = loadEnv("", "..", "BACKEND_");

export default defineConfig({
  // Run in the dev stack's frontend container, which reaches the backend by its
  // service name.
  input: `http://backend:${env.BACKEND_PORT}${env.BACKEND_API_STR}/openapi.json`,
  output: {
    path: "./src/client",
    // Format with the repo's Biome settings, so the output passes its checks.
    postProcess: ["biome:format"],
  },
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
    {
      // React Query options and keys per operation, such as
      // `booksReadBookOptions` and `booksReadBooksQueryKey`.
      name: "@tanstack/react-query",
      // The tables page by `?page`, not by infinite scrolling.
      infiniteQueryOptions: false,
      infiniteQueryKeys: false,
    },
  ],
});
