/** @file The books page: a Books tab and a Create tab. */

import { Tabs } from "@chakra-ui/react";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { booksReadBooksOptions } from "../../../client/@tanstack/react-query.gen";
import { BookPublicSchema } from "../../../client/schemas.gen";
import {
  SchemaTable,
  validatePageSearch,
} from "../../../components/Fields/SchemaTable";
import { BooksNew } from "./new";

/** The route for `/books`. */
export const Route = createFileRoute("/_layout/books/")({
  component: BooksIndex,
  validateSearch: validatePageSearch,
});

/** The Books tab, showing a page of books, and the Create tab, showing the form to add one. */
function BooksIndex() {
  const navigate = useNavigate({ from: Route.fullPath });
  return (
    <Tabs.Root defaultValue="books">
      <Tabs.List>
        <Tabs.Trigger value="books">Books</Tabs.Trigger>
        <Tabs.Trigger value="create">Create</Tabs.Trigger>
      </Tabs.List>
      <Tabs.Content value="books">
        <SchemaTable
          schema={BookPublicSchema}
          fields={["title", "author", "isbn"]}
          options={booksReadBooksOptions}
          onRowClick={(book) =>
            navigate({ to: "/books/$isbn", params: { isbn: book.isbn } })
          }
        />
      </Tabs.Content>
      <Tabs.Content value="create">
        <BooksNew />
      </Tabs.Content>
    </Tabs.Root>
  );
}
