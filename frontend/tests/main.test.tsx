/** @file Tests for the app's entry point. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";

test("the app opens on the books page", async () => {
  document.body.innerHTML = '<div id="root"></div>';
  await import("../src/main");

  await screen.findByRole("tab", { name: "Books" });

  expect(window.location.pathname).toBe("/books");
});
