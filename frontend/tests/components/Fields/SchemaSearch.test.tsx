/** @file Tests for `SchemaSearch`. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import {
  SchemaSearch,
  validateSearchFields,
} from "@/components/Fields/SchemaSearch";
import { renderWithProviders, ThingSchema } from "../../fixtures";

test("labels a field per property from the schema, none required, starting from the URL", async () => {
  renderWithProviders(
    <SchemaSearch schema={ThingSchema} fields={["name", "note"]} />,
    "/?name=Widget",
  );
  fireEvent.click(
    await screen.findByRole("button", { name: "Search Options" }),
  );

  expect((await screen.findByLabelText<HTMLInputElement>("Name")).value).toBe(
    "Widget",
  );
  expect(screen.getByLabelText<HTMLInputElement>("Note").value).toBe("");
  // `ThingSchema` requires a name, but searching never does.
  expect(screen.getByLabelText<HTMLInputElement>("Name").required).toBe(false);
});

test("folds away until opened, even with a search in the URL", async () => {
  renderWithProviders(
    <SchemaSearch schema={ThingSchema} fields={["name", "note"]} />,
    "/?name=Widget",
  );

  expect(screen.queryByRole("button", { name: "Search" })).toBeNull();
  fireEvent.click(
    await screen.findByRole("button", { name: "Search Options" }),
  );
  expect(await screen.findByRole("button", { name: "Search" })).toBeDefined();
  expect(screen.getByText("Use * as a wildcard.")).toBeDefined();
});

test("searching puts the values in the URL, without empty ones, on the first page", async () => {
  const router = renderWithProviders(
    <SchemaSearch schema={ThingSchema} fields={["name", "note"]} />,
    "/?page=3&note=Shiny",
  );
  fireEvent.click(
    await screen.findByRole("button", { name: "Search Options" }),
  );

  fireEvent.change(await screen.findByLabelText("Name"), {
    target: { value: "Wid*" },
  });
  fireEvent.change(screen.getByLabelText("Note"), { target: { value: "" } });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({ name: "Wid*" }),
  );
});

test("reads the URL's values as text", () => {
  expect(
    validateSearchFields({ name: "Widget", note: 42, page: 2 }, [
      "name",
      "note",
      "other",
    ]),
  ).toEqual({ name: "Widget", note: "42", other: undefined });
});
