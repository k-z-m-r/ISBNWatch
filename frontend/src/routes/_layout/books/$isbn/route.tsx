/** @file The layout around a book's pages: the Info, Prices and Tracking tabs above the current page. */

import { Stack } from "@chakra-ui/react";
import { createFileRoute, notFound, Outlet } from "@tanstack/react-router";
import { isAxiosError } from "axios";
import { booksReadBookOptions } from "@/client/@tanstack/react-query.gen";
import { RouteTabs } from "@/components/Common/RouteTabs";

/**
 * The route for `/books/$isbn` and the pages under it. It loads the book first,
 * showing the not-found page when the ISBN isn't valid or no book has it.
 */
export const Route = createFileRoute("/_layout/books/$isbn")({
  component: BooksIsbnRoute,
  loader: async ({ context: { queryClient }, params: { isbn } }) => {
    try {
      // Reuse the book if it's already cached, as when switching its tabs.
      return await queryClient.query({
        ...booksReadBookOptions({ path: { isbn } }),
        staleTime: "static",
      });
    } catch (error) {
      // The API answers 422 for an invalid ISBN, and 404 for an unknown one.
      const status = isAxiosError(error) ? error.response?.status : undefined;
      if (status === 404 || status === 422) {
        throw notFound();
      }
      // Any other failure shows on the page, as failed loads do.
    }
  },
});

/**
 * Tabs linking to the book's info, its prices and where they're tracked, above
 * the current page, titled with the book's title.
 */
function BooksIsbnRoute() {
  const { isbn } = Route.useParams();
  // Without the book, the title is just "ISBNWatch".
  const book = Route.useLoaderData();

  return (
    <>
      <title>{book ? `${book.title} · ISBNWatch` : "ISBNWatch"}</title>
      <Stack gap={4}>
        <RouteTabs
          tabs={[
            { label: "Info", to: `/books/${isbn}` },
            { label: "Prices", to: `/books/${isbn}/prices` },
            { label: "Tracking", to: `/books/${isbn}/tracking` },
          ]}
        />
        <Outlet />
      </Stack>
    </>
  );
}
