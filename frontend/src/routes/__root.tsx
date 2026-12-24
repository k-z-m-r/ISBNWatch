/** @file The root route, around every page: the page's title, the page, then the toasts. */

import type { QueryClient } from "@tanstack/react-query";
import {
  createRootRouteWithContext,
  HeadContent,
  Outlet,
} from "@tanstack/react-router";
import { ErrorComponent } from "@/components/Common/ErrorComponent";
import { NotFound } from "@/components/Common/NotFound";
import { Toaster } from "@/components/Common/Toaster";

/**
 * The root route, with the pages shown for errors and unknown addresses. Every
 * route's loader gets the query client, to load its data before it renders.
 * Its title is the default, for pages that don't set their own.
 */
export const Route = createRootRouteWithContext<{ queryClient: QueryClient }>()(
  {
    component: Root,
    head: () => ({ meta: [{ title: "ISBNWatch" }] }),
    errorComponent: ErrorComponent,
    notFoundComponent: NotFound,
  },
);

/** The current page's title, the page, and the toasts, inside the router. */
function Root() {
  return (
    <>
      <HeadContent />
      <Outlet />
      <Toaster />
    </>
  );
}
