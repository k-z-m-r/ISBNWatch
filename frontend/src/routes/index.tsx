import { Center, Heading, Text, VStack } from "@chakra-ui/react";
import { createFileRoute } from "@tanstack/react-router";

export const Route = createFileRoute("/")({
  component: Index,
});

function Index() {
  return (
    <Center minH="100vh" p={6} textAlign="center">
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
