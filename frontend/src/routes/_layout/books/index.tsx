/** @file The books page: a page of the saved books at a time. */

import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { booksReadBooksOptions } from "../../../client/@tanstack/react-query.gen";
import { BookPublicSchema } from "../../../client/schemas.gen";
import {
  SchemaTable,
  validatePageSearch,
} from "../../../components/Fields/SchemaTable";

/** The route for `/books`. */
export const Route = createFileRoute("/_layout/books/")({
  component: BooksIndex,
  validateSearch: validatePageSearch,
});

/**
 * A table of the books, a page at a time. Clicking a book goes to its page, and
 * hovering it starts loading its cover.
 */
function BooksIndex() {
  const navigate = useNavigate();
  return (
    <SchemaTable
      schema={BookPublicSchema}
      fields={["title", "author", "isbn"]}
      options={booksReadBooksOptions}
      onRowClick={(book) =>
        navigate({ to: "/books/$isbn", params: { isbn: book.isbn } })
      }
      onRowHover={(book) => {
        // Open Library can take a few seconds to send a cover, so start early
        // and let the browser keep it for the book's page.
        if (book.imageUrl !== null) {
          new window.Image().src = book.imageUrl;
        }
      }}
    />
  );
}
