/** @file The layout around every page: a header with the app's logo and the dark mode switch, above the page. */

import { Flex, Image } from "@chakra-ui/react";
import { createFileRoute, Outlet } from "@tanstack/react-router";
import { ColorModeSwitch } from "@/components/Common/ColorModeSwitch";
import { Link } from "@/components/Common/Link";

/** The pathless route that wraps every page in the layout. */
export const Route = createFileRoute("/_layout")({
  component: Layout,
});

/**
 * A header with the logo linking to the index page and, across from it, the
 * dark mode switch, above the current page.
 */
function Layout() {
  return (
    <Flex direction="column" minH="100vh">
      <Flex
        as="header"
        justify="space-between"
        align="center"
        borderBottomWidth="1px"
        px={6}
        py={4}
      >
        <Link to="/">
          <Image src="/logo.svg" alt="ISBNWatch" h="8" />
        </Link>
        <ColorModeSwitch />
      </Flex>
      <Flex as="main" direction="column" flex="1" p={6}>
        <Outlet />
      </Flex>
    </Flex>
  );
}
