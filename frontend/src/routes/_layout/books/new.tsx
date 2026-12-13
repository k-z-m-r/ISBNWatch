/** @file The page for adding a book by its ISBN. */

import { Box } from "@chakra-ui/react";
import { useQueryClient } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { BooksService } from "../../../client";
import { BookCreateSchema } from "../../../client/schemas.gen";
import { SchemaForm } from "../../../components/Fields/SchemaForm";

/** The route for `/books/new`. */
export const Route = createFileRoute("/_layout/books/new")({
  component: BooksNew,
});

/** A form that adds a book by its ISBN, then goes to the book's page. */
export function BooksNew() {
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  return (
    <Box p={6} maxW="md">
      <SchemaForm
        schema={BookCreateSchema}
        action={BooksService.createBook}
        onSuccess={(book) => {
          // Refetch the books, so the table includes the new one.
          queryClient.invalidateQueries({ queryKey: ["books"] });
          navigate({ to: "/books/$isbn", params: { isbn: book.isbn } });
        }}
      />
    </Box>
  );
}
