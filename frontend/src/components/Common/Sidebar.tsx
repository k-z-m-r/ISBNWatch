/** @file The collapsible navbar on the left of every page. */

import {
  Box,
  HStack,
  IconButton,
  Link,
  Separator,
  VStack,
} from "@chakra-ui/react";
import { Link as RouterLink } from "@tanstack/react-router";
import { useState } from "react";
import { FiBook, FiChevronLeft, FiChevronRight } from "react-icons/fi";

/** The pages the navbar links to, in order, each with its icon. */
const items = [{ title: "Books", path: "/books", icon: FiBook }] as const;

/**
 * A vertical list of links to the app's pages, highlighting the current one.
 * It starts collapsed, and an arrow at its top expands and collapses it.
 */
export function Sidebar() {
  const [open, setOpen] = useState(false);
  return (
    <Box as="nav" borderRightWidth="1px" minW={open ? "48" : undefined} p={2}>
      <VStack align="stretch" gap={1}>
        <IconButton
          aria-label={open ? "Collapse navbar" : "Expand navbar"}
          aria-expanded={open}
          variant="ghost"
          size="sm"
          alignSelf="flex-end"
          onClick={() => setOpen((current) => !current)}
        >
          {open ? <FiChevronLeft /> : <FiChevronRight />}
        </IconButton>
        {open && <Separator />}
        {open &&
          items.map((item) => (
            <Link key={item.path} asChild px={3} py={2} borderRadius="md">
              <RouterLink
                to={item.path}
                activeProps={{ style: { fontWeight: "bold" } }}
              >
                <HStack gap={2}>
                  <item.icon />
                  {item.title}
                </HStack>
              </RouterLink>
            </Link>
          ))}
      </VStack>
    </Box>
  );
}
