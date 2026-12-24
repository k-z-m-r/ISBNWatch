/** @file Tests for `ThemeToggle`. */

import { fireEvent, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { ThemeToggle } from "@/components/Common/ThemeToggle";
import { renderWithProviders } from "../../fixtures";

test("switches to dark mode, then back to light", async () => {
  renderWithProviders(<ThemeToggle />);
  const html = document.documentElement;

  fireEvent.click(
    await screen.findByRole("button", { name: "Switch to dark mode" }),
  );
  expect(html.classList.contains("dark")).toBe(true);

  fireEvent.click(screen.getByRole("button", { name: "Switch to light mode" }));
  expect(html.classList.contains("dark")).toBe(false);
});
