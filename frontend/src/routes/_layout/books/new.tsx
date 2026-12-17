/** @file The page for adding a book by its ISBN. */

import { useQueryClient } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import {
  booksCreateBookMutation,
  booksReadBooksQueryKey,
} from "@/client/@tanstack/react-query.gen";
import { BookCreateSchema } from "@/client/schemas.gen";
import { toaster } from "@/components/Common/Toaster";
import { SchemaForm } from "@/components/Fields/SchemaForm";

/** The route for `/books/new`. */
export const Route = createFileRoute("/_layout/books/new")({
  component: BooksNew,
});

/** A form that adds a book by its ISBN, then says so and goes to the book's page. */
function BooksNew() {
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  return (
    <SchemaForm
      schema={BookCreateSchema}
      mutation={booksCreateBookMutation()}
      onSuccess={(book) => {
        toaster.create({ type: "success", title: `Added ${book.title}` });
        // Refetch the books, so the table includes the new one.
        queryClient.invalidateQueries({ queryKey: booksReadBooksQueryKey() });
        navigate({ to: "/books/$isbn", params: { isbn: book.isbn } });
      }}
    />
  );
}
