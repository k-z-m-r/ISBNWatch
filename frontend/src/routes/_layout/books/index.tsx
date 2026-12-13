/** @file The books page: a Books tab and a Create tab. */

import { Box, Tabs } from "@chakra-ui/react";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { type BookPublic, BooksService } from "../../../client";
import { BookPublicSchema } from "../../../client/schemas.gen";
import { SchemaTable } from "../../../components/Fields/SchemaTable";
import { BooksNew } from "./new";

/** The route for `/books`. */
export const Route = createFileRoute("/_layout/books/")({
  component: BooksIndex,
  // The page of the table, as `?page=2`. Without it, the table shows page 1.
  validateSearch: (search: Record<string, unknown>): { page?: number } => ({
    page: Number(search.page) || undefined,
  }),
});

/** The Books and Create tabs: Books, selected, shows a page of the books, and Create the form to add one. */
function BooksIndex() {
  const { page = 1 } = Route.useSearch();
  const navigate = useNavigate({ from: Route.fullPath });
  return (
    <Box p={6}>
      <Tabs.Root defaultValue="books">
        <Tabs.List>
          <Tabs.Trigger value="books">Books</Tabs.Trigger>
          <Tabs.Trigger value="create">Create</Tabs.Trigger>
        </Tabs.List>
        <Tabs.Content value="books">
          <SchemaTable
            schema={BookPublicSchema}
            columns={["title", "author", "isbn"]}
            action={BooksService.readBooks}
            queryKey={["books"]}
            page={page}
            onPageChange={(newPage) => navigate({ search: { page: newPage } })}
            onRowClick={(book: BookPublic) =>
              navigate({ to: "/books/$isbn", params: { isbn: book.isbn } })
            }
          />
        </Tabs.Content>
        <Tabs.Content value="create">
          <BooksNew />
        </Tabs.Content>
      </Tabs.Root>
    </Box>
  );
}
