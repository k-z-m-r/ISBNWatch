/** @file Dummy data, mocks and render helpers shared by the tests. */

import { ChakraProvider } from "@chakra-ui/react";
import { QueryClientProvider } from "@tanstack/react-query";
import {
  type AnyRoute,
  createMemoryHistory,
  createRootRoute,
  createRouter,
  RouterProvider,
} from "@tanstack/react-router";
import { render } from "@testing-library/react";
import { AxiosError, type AxiosResponse } from "axios";
import type { ReactNode } from "react";
import { afterEach, vi } from "vitest";
import type { StoreFrontPrices } from "@/client/types.gen";
import { ThemeProvider } from "@/components/Common/ThemeProvider";
import { Toaster, toaster } from "@/components/Common/Toaster";
import { createQueryClient } from "@/lib/queryClient";
import { routeTree } from "@/routeTree.gen";
import { system } from "@/theme";

// The saved theme outlives each test, so the next one starts light, as a first
// visit does. A test can save one before it renders, as a returning visit.
afterEach(() => localStorage.clear());

/** A dummy schema, shaped like the generated ones. */
export const ThingSchema = {
  properties: {
    name: { type: "string", title: "Name", description: "The thing's name." },
    note: { type: "string", title: "Note", description: "A note about it." },
  },
  type: "object",
  required: ["name"],
} as const;

/** A dummy book, with a cover, as the API returns it. */
export const book = {
  id: "00000000-0000-0000-0000-000000000000",
  isbn: "9780000000002",
  title: "A Book",
  author: "An Author",
  imageUrl: "https://example.com/cover.jpg",
};

/** A dummy price, as the API returns it, its listing named after its time. */
export function price(
  priceCents: number,
  shippingCents: number,
  timestamp: string,
) {
  return {
    id: timestamp,
    priceCents,
    shippingCents,
    totalCents: priceCents + shippingCents,
    listingUrl: `https://example.com/${timestamp}`,
    timestamp,
  };
}

/** A book's dummy prices at two stores, as the API groups them: Barnes and Noble's dropped, and eBay's has shipping. */
export const storeFronts: StoreFrontPrices[] = [
  {
    storeFront: "Barnes and Noble",
    condition: "New",
    prices: [
      price(1299, 0, "2026-01-01T00:00:00Z"),
      price(1199, 0, "2026-01-02T00:00:00Z"),
    ],
  },
  {
    storeFront: "eBay",
    condition: "New",
    prices: [price(1199, 399, "2026-01-01T00:00:05Z")],
  },
];

/** An error like the API client throws for a response with this `detail`, and this `status` if given. */
export function apiError(detail: unknown, status?: number) {
  return new AxiosError("Request failed", undefined, undefined, null, {
    data: { detail },
    status,
  } as AxiosResponse);
}

/** Make a generated service call answer with `data`. */
export function mockService<Service extends object>(
  service: Service,
  method: keyof Service,
  data: unknown,
) {
  vi.spyOn(service, method as never).mockResolvedValue({ data } as never);
}

/**
 * Render `routeTree` at `path`, inside the app's providers, and return its
 * router. Its loaders get the query client, which doesn't retry failed calls.
 */
function renderRoutes(routeTree: AnyRoute, path: string) {
  const queryClient = createQueryClient();
  queryClient.setDefaultOptions({ queries: { retry: false } });

  const router = createRouter({
    routeTree,
    history: createMemoryHistory({ initialEntries: [path] }),
    context: { queryClient },
  });

  // The toasts outlive each test's render, so start without an earlier test's.
  toaster.remove();

  // jsdom doesn't implement scrolling, and the router scrolls on every
  // navigation, so jsdom would log "Not implemented: window.scrollTo" each time.
  vi.spyOn(window, "scrollTo").mockImplementation(() => {});

  render(
    <ChakraProvider value={system}>
      <ThemeProvider>
        <QueryClientProvider client={queryClient}>
          <RouterProvider router={router} />
        </QueryClientProvider>
      </ThemeProvider>
    </ChakraProvider>,
  );

  return router;
}

/** Render `ui` alone inside the app's providers, with the toasts, at `path`, and return its router. */
export function renderWithProviders(ui: ReactNode, path = "/") {
  const root = createRootRoute({
    component: () => (
      <>
        {ui}
        <Toaster />
      </>
    ),
  });

  return renderRoutes(root, path);
}

/** Render the app at `path`, whose root route renders the toasts, and return its router. */
export function renderAt(path: string) {
  return renderRoutes(routeTree, path);
}
