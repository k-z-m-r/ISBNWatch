/** @file The page for adding a book by its ISBN. */

import { useQueryClient } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import {
  booksCreateBookMutation,
  booksReadBooksQueryKey,
} from "@/client/@tanstack/react-query.gen";
import { BookCreateSchema } from "@/client/schemas.gen";
import { Title } from "@/components/Common/Title";
import { SchemaForm } from "@/components/Fields/SchemaForm";

/** The route for `/books/new`. */
export const Route = createFileRoute("/_layout/books/new")({
  component: BooksNew,
});

/** A form that adds a book by its ISBN, then goes to the book's page. The query client toasts whether it worked. */
function BooksNew() {
  const queryClient = useQueryClient();
  const navigate = useNavigate();

  return (
    <>
      <Title title="Add a book" />
      <SchemaForm
        schema={BookCreateSchema}
        mutation={{
          ...booksCreateBookMutation(),
          meta: { success: "Book added" },
        }}
        onSuccess={(book) => {
          // Refetch the books, so the table includes the new one.
          queryClient.invalidateQueries({ queryKey: booksReadBooksQueryKey() });
          navigate({ to: "/books/$isbn", params: { isbn: book.isbn } });
        }}
      />
    </>
  );
}
