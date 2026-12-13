/** @file The layout around every page: a header with the app's name, and the navbar beside the page. */

import { Box, Flex } from "@chakra-ui/react";
import { createFileRoute, Outlet } from "@tanstack/react-router";
import { Link } from "../components/Common/Link";
import { Sidebar } from "../components/Common/Sidebar";

/** The pathless route that wraps every page in the layout. */
export const Route = createFileRoute("/_layout")({
  component: Layout,
});

/** A header with "ISBNWatch" linking to the index page, above the navbar and the current page. */
function Layout() {
  return (
    <Flex direction="column" minH="100vh">
      <Box as="header" borderBottomWidth="1px" px={6} py={4}>
        <Link to="/" fontSize="xl" fontWeight="bold" color="teal.600">
          ISBNWatch
        </Link>
      </Box>
      <Flex flex="1">
        <Sidebar />
        <Flex as="main" direction="column" flex="1" p={6}>
          <Outlet />
        </Flex>
      </Flex>
    </Flex>
  );
}
