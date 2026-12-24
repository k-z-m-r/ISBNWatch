/** @file The page shown at an address with no page, with a link home. */

import { Flex, Heading, Text } from "@chakra-ui/react";
import { Link } from "./Link";

/** "Page not found", with a link to the index page. */
export function NotFound() {
  return (
    <>
      <title>Not found · ISBNWatch</title>
      <Flex
        direction="column"
        align="center"
        justify="center"
        gap={4}
        minH="100vh"
        p={6}
      >
        <Heading>Page not found</Heading>
        <Text>There's no page at this address.</Text>
        <Link to="/">Go to your books</Link>
      </Flex>
    </>
  );
}
