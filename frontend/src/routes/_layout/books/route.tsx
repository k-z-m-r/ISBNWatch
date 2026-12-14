/** @file The layout around the books pages: the Books and Create tabs above the current page. */

import { Stack } from "@chakra-ui/react";
import { createFileRoute, Outlet } from "@tanstack/react-router";
import { RouteTabs } from "../../../components/Common/RouteTabs";

/** The route for `/books` and the pages under it. */
export const Route = createFileRoute("/_layout/books")({
  component: BooksRoute,
});

/** Tabs linking to the books list and the form to add a book, above the current page. */
function BooksRoute() {
  return (
    <Stack gap={4}>
      <RouteTabs
        tabs={[
          { label: "Books", to: "/books" },
          { label: "Create", to: "/books/new" },
        ]}
      />
      <Outlet />
    </Stack>
  );
}
