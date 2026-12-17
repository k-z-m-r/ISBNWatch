/** @file The app's entry point: points the API client at the backend and renders the router with a query client and toasts. */

import { ChakraProvider } from "@chakra-ui/react";
import { QueryClientProvider } from "@tanstack/react-query";
import { createRouter, RouterProvider } from "@tanstack/react-router";
import { StrictMode } from "react";
import ReactDOM from "react-dom/client";
import { client } from "./client/client.gen";
import { Toaster } from "./components/Common/Toaster";
import { createQueryClient } from "./lib/queryClient";
import { routeTree } from "./routeTree.gen";
import { system } from "./theme";

// Send API calls to the backend at FRONTEND_API_URL.
client.setConfig({ baseURL: import.meta.env.FRONTEND_API_URL });

/** The cache for the API calls made through React Query, toasting failed ones. */
const queryClient = createQueryClient();

/** The app's router, built from the generated route tree. */
const router = createRouter({ routeTree });
declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router;
  }
}

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <StrictMode>
    <ChakraProvider value={system}>
      <QueryClientProvider client={queryClient}>
        <RouterProvider router={router} />
        <Toaster />
      </QueryClientProvider>
    </ChakraProvider>
  </StrictMode>,
);
