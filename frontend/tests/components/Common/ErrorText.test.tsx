/** @file Tests for `ErrorText`. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { ErrorText } from "../../../src/components/Common/ErrorText";
import { renderWithProviders } from "../../fixtures";

test("shows the error's message", async () => {
  renderWithProviders(<ErrorText error={new Error("Offline")} />);

  expect(await screen.findByText("Offline")).toBeDefined();
});
