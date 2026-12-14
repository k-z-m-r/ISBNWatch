/** @file Tests for `RouteTabs`. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { RouteTabs } from "../../../src/components/Common/RouteTabs";
import { renderWithProviders } from "../../fixtures";

test("links each tab to its page, selecting the current page's", async () => {
  renderWithProviders(
    <RouteTabs
      tabs={[
        { label: "Here", to: "/" },
        { label: "There", to: "/there" },
      ]}
    />,
  );

  const here = await screen.findByRole("tab", { name: "Here" });
  const there = screen.getByRole("tab", { name: "There" });

  expect(here.getAttribute("aria-selected")).toBe("true");
  expect(there.getAttribute("href")).toBe("/there");
});
