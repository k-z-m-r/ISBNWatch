/** @file Tests for `SchemaValue`. */

import { DataList } from "@chakra-ui/react";
import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { SchemaValue } from "../../../src/components/Fields/SchemaValue";
import { renderWithProviders, ThingSchema } from "../../fixtures";

test("labels the value with the property's title", async () => {
  renderWithProviders(
    <DataList.Root>
      <SchemaValue schema={ThingSchema} name="name" value="Widget" />
    </DataList.Root>,
  );

  expect(await screen.findByText("Name")).toBeDefined();
  expect(screen.getByText("Widget")).toBeDefined();
});
