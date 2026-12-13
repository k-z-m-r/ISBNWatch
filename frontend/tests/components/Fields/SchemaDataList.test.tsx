/** @file Tests for `SchemaDataList`. */

import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { SchemaDataList } from "../../../src/components/Fields/SchemaDataList";
import { renderWithProviders, ThingSchema } from "../../fixtures";

test("labels each chosen property's value with its title", async () => {
  renderWithProviders(
    <SchemaDataList
      schema={ThingSchema}
      fields={["name"]}
      item={{ name: "Widget", note: "Shiny" }}
    />,
  );

  expect(await screen.findByText("Name")).toBeDefined();
  expect(screen.getByText("Widget")).toBeDefined();
  expect(screen.queryByText("Shiny")).toBeNull();
});
