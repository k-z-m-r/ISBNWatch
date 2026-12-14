/** @file Tests for the app's entry point. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";

test("the index page says ISBNWatch", async () => {
  document.body.innerHTML = '<div id="root"></div>';
  await import("../src/main");

  const heading = await screen.findByRole("heading", { name: "ISBNWatch" });
  const tagline = screen.getByText("Track book prices by ISBN.");

  expect(heading).toBeDefined();
  expect(tagline).toBeDefined();
});
