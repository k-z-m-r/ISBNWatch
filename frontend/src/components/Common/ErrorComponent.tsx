/** @file The page shown when a page fails to render, with a link home. */

import { Flex, Heading, Text } from "@chakra-ui/react";
import { Link } from "./Link";

/** "Something went wrong", with a link to the index page. */
export function ErrorComponent() {
  return (
    <>
      <title>Error · ISBNWatch</title>
      <Flex
        direction="column"
        align="center"
        justify="center"
        gap={4}
        minH="100vh"
        p={6}
      >
        <Heading>Something went wrong</Heading>
        <Text>Reload the page to try again.</Text>
        <Link to="/">Go to your books</Link>
      </Flex>
    </>
  );
}
