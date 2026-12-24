/** @file Tests for `Toaster`. */

import { act, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { toaster } from "@/components/Common/Toaster";
import { renderWithProviders } from "../../fixtures";

test("shows a toast's title", async () => {
  renderWithProviders(null);

  act(() => {
    toaster.create({ type: "success", title: "Saved" });
  });

  expect(await screen.findByText("Saved")).toBeDefined();
});
