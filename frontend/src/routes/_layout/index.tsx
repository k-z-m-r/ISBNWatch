/** @file The index page, which sends you to the books page. */

import { createFileRoute, redirect } from "@tanstack/react-router";

/** The route for `/`, which redirects to `/books`. */
export const Route = createFileRoute("/_layout/")({
  beforeLoad: () => {
    throw redirect({ to: "/books" });
  },
});
