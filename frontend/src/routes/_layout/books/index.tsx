/** @file The books page: a search, above a page of the saved books at a time. */

import { Stack } from "@chakra-ui/react";
import { createFileRoute } from "@tanstack/react-router";
import { booksReadBooksOptions } from "@/client/@tanstack/react-query.gen";
import { BookPublicSchema } from "@/client/schemas.gen";
import { Title } from "@/components/Common/Title";
import {
  SchemaSearch,
  validateSearchFields,
} from "@/components/Fields/SchemaSearch";
import {
  SchemaTable,
  validateTableSearch,
} from "@/components/Fields/SchemaTable";

/** The route for `/books`. */
export const Route = createFileRoute("/_layout/books/")({
  component: BooksIndex,
  validateSearch: (search: Record<string, unknown>) => ({
    ...validateTableSearch(search),
    ...validateSearchFields(search, ["title", "author", "isbn"]),
  }),
});

/**
 * A search by title, author and ISBN, above a table of the books it finds, a
 * page at a time. Each book links to its page, and hovering it starts loading
 * its cover.
 */
function BooksIndex() {
  const { title, author, isbn } = Route.useSearch();
  return (
    <Stack gap={6}>
      <Title title="Books" />
      <SchemaSearch
        schema={BookPublicSchema}
        fields={["title", "author", "isbn"]}
      />
      <SchemaTable
        schema={BookPublicSchema}
        fields={["title", "author", "isbn"]}
        options={booksReadBooksOptions}
        filters={{ title, author, isbn }}
        defaultLimit={20}
        defaultSort={["author", "title"]}
        link={(book) => ({ to: "/books/$isbn", params: { isbn: book.isbn } })}
        onRowHover={(book) => {
          // Open Library can take a few seconds to send a cover, so start early
          // and let the browser keep it for the book's page.
          if (book.imageUrl !== null) {
            new window.Image().src = book.imageUrl;
          }
        }}
      />
    </Stack>
  );
}
