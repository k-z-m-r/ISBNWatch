/** @file The collapsible navbar on the left of every page. */

import { Box, HStack, IconButton, Separator, VStack } from "@chakra-ui/react";
import { useState } from "react";
import { FiBook, FiChevronLeft, FiChevronRight } from "react-icons/fi";
import { Link } from "./Link";

/** The pages the navbar links to, in order, each with its icon. */
const items = [{ title: "Books", path: "/books", icon: FiBook }] as const;

/** The props of `Sidebar`. */
type SidebarProps = {
  /** Whether the navbar starts expanded. */
  defaultOpen?: boolean;
};

/**
 * A vertical list of links to the app's pages, highlighting the current one.
 * An arrow at its top expands and collapses it.
 */
export function Sidebar({ defaultOpen = false }: SidebarProps) {
  const [open, setOpen] = useState(defaultOpen);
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
        {open && (
          <>
            <Separator />
            {items.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                activeProps={{ fontWeight: "bold" }}
                px={3}
                py={2}
                borderRadius="md"
              >
                <HStack gap={2}>
                  <item.icon />
                  {item.title}
                </HStack>
              </Link>
            ))}
          </>
        )}
      </VStack>
    </Box>
  );
}
