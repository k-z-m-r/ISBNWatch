/** @file The index page: the app's name and what it does. */

import { Center, Heading, Text, VStack } from "@chakra-ui/react";
import { createFileRoute } from "@tanstack/react-router";

/** The route for `/`. */
export const Route = createFileRoute("/_layout/")({
  component: Index,
});

/** The app's name above a line on what it does. */
function Index() {
  return (
    <Center flex="1" p={6} textAlign="center">
      <VStack gap={4}>
        <Heading as="h1" size="5xl" color="teal.600">
          ISBNWatch
        </Heading>
        <Text fontSize="lg" color="fg.muted">
          Track book prices by ISBN.
        </Text>
      </VStack>
    </Center>
  );
}
