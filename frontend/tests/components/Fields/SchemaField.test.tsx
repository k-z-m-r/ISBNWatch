/** @file Tests for `SchemaField`. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { SchemaField } from "../../../src/components/Fields/SchemaField";
import { renderWithProviders, ThingSchema } from "../../fixtures";

test("labels a required input with the property's title", async () => {
  renderWithProviders(
    <SchemaField
      schema={ThingSchema}
      name="name"
      value=""
      onChange={() => {}}
    />,
  );

  const input = await screen.findByRole("textbox", { name: /Name/ });

  expect(input.hasAttribute("required")).toBe(true);
});
