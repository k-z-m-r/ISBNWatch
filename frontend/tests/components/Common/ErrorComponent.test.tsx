/** @file Tests for `ErrorComponent`. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { ErrorComponent } from "@/components/Common/ErrorComponent";
import { renderWithProviders } from "../../fixtures";

test("says something went wrong, linking home", async () => {
  renderWithProviders(<ErrorComponent />);

  await screen.findByRole("heading", { name: "Something went wrong" });

  const link = screen.getByRole("link", { name: "Go to your books" });
  expect(link.getAttribute("href")).toBe("/");
});
