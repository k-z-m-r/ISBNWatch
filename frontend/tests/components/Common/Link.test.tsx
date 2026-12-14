/** @file Tests for `Link`. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { Link } from "../../../src/components/Common/Link";
import { renderWithProviders } from "../../fixtures";

test("links to the route it's given", async () => {
  renderWithProviders(<Link to="/">Home</Link>);

  const link = await screen.findByRole("link", { name: "Home" });

  expect(link.getAttribute("href")).toBe("/");
});
