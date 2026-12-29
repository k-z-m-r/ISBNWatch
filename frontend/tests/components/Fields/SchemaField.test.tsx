/** @file Tests for `SchemaField`. */

import { fireEvent, screen } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { SchemaField } from "@/components/Fields/SchemaField";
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

test("shows the property's description in a hint opened by its icon, not under the input", async () => {
  // The hint places itself with a `ResizeObserver`, and jsdom has none.
  vi.stubGlobal(
    "ResizeObserver",
    class {
      observe() {}
      disconnect() {}
    },
  );
  renderWithProviders(
    <SchemaField
      schema={ThingSchema}
      name="name"
      value=""
      onChange={() => {}}
    />,
  );
  expect(screen.queryByText("The thing's name.")).toBeNull();

  fireEvent.click(await screen.findByRole("button", { name: "About Name" }));

  expect(await screen.findByText("The thing's name.")).toBeDefined();
});
