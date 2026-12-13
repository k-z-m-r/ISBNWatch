/** @file Tests for `ErrorText`. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { ErrorText } from "../../../src/components/Common/ErrorText";
import { renderWithChakra } from "../Fields/fixtures";

test("shows the error's message", () => {
  renderWithChakra(<ErrorText error={new Error("Offline")} />);

  expect(screen.getByText("Offline")).toBeDefined();
});
