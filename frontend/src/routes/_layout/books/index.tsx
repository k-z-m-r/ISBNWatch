/** @file The books page: a Books tab and a Create tab. */

import { Box, Tabs } from "@chakra-ui/react";
import { createFileRoute } from "@tanstack/react-router";
import { BooksNew } from "./new";

/** The route for `/books`. */
export const Route = createFileRoute("/_layout/books/")({
  component: BooksIndex,
});

/** The Books and Create tabs, with Books selected and Create showing the form to add a book. */
function BooksIndex() {
  return (
    <Box p={6}>
      <Tabs.Root defaultValue="books">
        <Tabs.List>
          <Tabs.Trigger value="books">Books</Tabs.Trigger>
          <Tabs.Trigger value="create">Create</Tabs.Trigger>
        </Tabs.List>
        <Tabs.Content value="books" />
        <Tabs.Content value="create">
          <BooksNew />
        </Tabs.Content>
      </Tabs.Root>
    </Box>
  );
}
