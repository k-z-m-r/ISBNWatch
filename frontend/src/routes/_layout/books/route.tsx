/** @file The layout around the books pages: the Books and Create tabs above the current page. */

import { Stack, Tabs } from "@chakra-ui/react";
import {
  createFileRoute,
  Link,
  Outlet,
  useLocation,
  useNavigate,
} from "@tanstack/react-router";

/** The layout route for `/books` and the pages under it. */
export const Route = createFileRoute("/_layout/books")({
  component: BooksRoute,
});

/** Tabs linking to the books list and the form to add a book, with the current one selected. */
function BooksRoute() {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  return (
    <Stack gap={4}>
      <Tabs.Root
        value={pathname}
        // Lets the keyboard change pages too, through the router.
        navigate={({ value }) => navigate({ to: value })}
      >
        <Tabs.List>
          <Tabs.Trigger value="/books" asChild>
            <Link to="/books">Books</Link>
          </Tabs.Trigger>
          <Tabs.Trigger value="/books/new" asChild>
            <Link to="/books/new">Create</Link>
          </Tabs.Trigger>
        </Tabs.List>
      </Tabs.Root>
      <Outlet />
    </Stack>
  );
}
