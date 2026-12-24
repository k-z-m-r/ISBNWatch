/** @file The app's entry point: renders the router with a query client and the saved theme. */

import { ChakraProvider, Spinner } from "@chakra-ui/react";
import { QueryClientProvider } from "@tanstack/react-query";
import { createRouter, RouterProvider } from "@tanstack/react-router";
import { ThemeProvider } from "next-themes";
import { StrictMode } from "react";
import ReactDOM from "react-dom/client";
import { createQueryClient } from "./lib/queryClient";
import { routeTree } from "./routeTree.gen";
import { system } from "./theme";

/** The cache for the API calls made through React Query, toasting failed ones. */
const queryClient = createQueryClient();

/**
 * The app's router, built from the generated route tree, giving loaders the
 * query client. Hovering a link starts loading its page, and a page that takes
 * longer than a second to load shows a spinner meanwhile.
 */
const router = createRouter({
  routeTree,
  context: { queryClient },
  defaultPreload: "intent",
  defaultPendingComponent: Spinner,
});
declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router;
  }
}

ReactDOM.createRoot(document.getElementById("root") as HTMLElement).render(
  <StrictMode>
    <ChakraProvider value={system}>
      {/*
       * The light or dark theme, as Chakra's class on `<html>`, saved in the
       * browser so reloads and new tabs keep it. It starts light, without
       * following the operating system.
       */}
      <ThemeProvider
        attribute="class"
        defaultTheme="light"
        enableSystem={false}
        disableTransitionOnChange
      >
        <QueryClientProvider client={queryClient}>
          <RouterProvider router={router} />
        </QueryClientProvider>
      </ThemeProvider>
    </ChakraProvider>
  </StrictMode>,
);
