/** @file The books page: a page of the saved books at a time. */

import { createFileRoute } from "@tanstack/react-router";
import { booksReadBooksOptions } from "@/client/@tanstack/react-query.gen";
import { BookPublicSchema } from "@/client/schemas.gen";
import { Title } from "@/components/Common/Title";
import {
  SchemaTable,
  validateTableSearch,
} from "@/components/Fields/SchemaTable";

/** The route for `/books`. */
export const Route = createFileRoute("/_layout/books/")({
  component: BooksIndex,
  validateSearch: validateTableSearch,
});

/**
 * A table of the books, a page at a time. Each book links to its page, and
 * hovering it starts loading its cover.
 */
function BooksIndex() {
  return (
    <>
      <Title title="Books" />
      <SchemaTable
        schema={BookPublicSchema}
        fields={["title", "author", "isbn"]}
        options={booksReadBooksOptions}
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
    </>
  );
}
