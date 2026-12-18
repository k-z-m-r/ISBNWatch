/** @file The root route, around every page: the page, then the toasts. */

import type { QueryClient } from "@tanstack/react-query";
import { createRootRouteWithContext, Outlet } from "@tanstack/react-router";
import { ErrorComponent } from "@/components/Common/ErrorComponent";
import { NotFound } from "@/components/Common/NotFound";
import { Toaster } from "@/components/Common/Toaster";

/**
 * The root route, with the pages shown for errors and unknown addresses. Every
 * route's loader gets the query client, to load its data before it renders.
 */
export const Route = createRootRouteWithContext<{ queryClient: QueryClient }>()(
  {
    component: Root,
    errorComponent: ErrorComponent,
    notFoundComponent: NotFound,
  },
);

/** The current page, with the toasts inside the router. */
function Root() {
  return (
    <>
      <Outlet />
      <Toaster />
    </>
  );
}
