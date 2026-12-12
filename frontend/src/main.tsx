/** @file The app's entry point: points the API client at the backend and renders the router. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import { createRouter, RouterProvider } from "@tanstack/react-router";
import { StrictMode } from "react";
import ReactDOM from "react-dom/client";
import { client } from "./client/client.gen";
import { routeTree } from "./routeTree.gen";

// Send API calls to the backend at FRONTEND_API_URL.
client.setConfig({ baseURL: import.meta.env.FRONTEND_API_URL });

/** The app's router, built from the generated route tree. */
const router = createRouter({ routeTree });
declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router;
  }
}

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <StrictMode>
    <ChakraProvider value={defaultSystem}>
      <RouterProvider router={router} />
    </ChakraProvider>
  </StrictMode>,
);
