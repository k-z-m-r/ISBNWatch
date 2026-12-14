/** @file The layout around a book's pages: the Info and Prices tabs above the current page. */

import { Stack } from "@chakra-ui/react";
import { createFileRoute, Outlet } from "@tanstack/react-router";
import { RouteTabs } from "../../../../components/Common/RouteTabs";

/** The route for `/books/$isbn` and the pages under it. */
export const Route = createFileRoute("/_layout/books/$isbn")({
  component: BooksIsbnRoute,
});

/** Tabs linking to the book's info and its prices, above the current page. */
function BooksIsbnRoute() {
  const { isbn } = Route.useParams();
  return (
    <Stack gap={4}>
      <RouteTabs
        tabs={[
          { label: "Info", to: `/books/${isbn}` },
          { label: "Prices", to: `/books/${isbn}/prices` },
        ]}
      />
      <Outlet />
    </Stack>
  );
}
