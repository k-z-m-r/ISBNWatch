/** @file The books page. A placeholder until its tabs are added. */

import { Heading } from "@chakra-ui/react";
import { createFileRoute } from "@tanstack/react-router";

/** The route for `/books`. */
export const Route = createFileRoute("/_layout/books/")({
  component: Books,
});

/** The books page. */
function Books() {
  return (
    <Heading as="h1" p={6}>
      Books
    </Heading>
  );
}
