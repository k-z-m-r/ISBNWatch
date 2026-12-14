/** @file Tabs that link to pages, with the current page's tab selected. */

import { Tabs } from "@chakra-ui/react";
import { Link, useLocation, useNavigate } from "@tanstack/react-router";

/** The props of `RouteTabs`. */
type RouteTabsProps = {
  /** The tabs, in order: each one's label and the path it links to, such as `/books`. */
  tabs: { label: string; to: string }[];
};

/** A tab per page, each a link, with the tab of the page you're on selected. */
export function RouteTabs({ tabs }: RouteTabsProps) {
  const { pathname } = useLocation();
  const navigate = useNavigate();
  return (
    <Tabs.Root
      value={pathname}
      // Lets the keyboard change pages too, through the router.
      navigate={({ value }) => navigate({ to: value })}
    >
      <Tabs.List>
        {tabs.map(({ label, to }) => (
          <Tabs.Trigger key={to} value={to} asChild>
            <Link to={to}>{label}</Link>
          </Tabs.Trigger>
        ))}
      </Tabs.List>
    </Tabs.Root>
  );
}
