/** @file The root route, around every page: the page, then the toasts. */

import { createRootRoute, Outlet } from "@tanstack/react-router";
import { ErrorComponent } from "@/components/Common/ErrorComponent";
import { NotFound } from "@/components/Common/NotFound";
import { Toaster } from "@/components/Common/Toaster";

/** The root route, with the pages shown for errors and unknown addresses. */
export const Route = createRootRoute({
  component: Root,
  errorComponent: ErrorComponent,
  notFoundComponent: NotFound,
});

/** The current page, with the toasts inside the router. */
function Root() {
  return (
    <>
      <Outlet />
      <Toaster />
    </>
  );
}
