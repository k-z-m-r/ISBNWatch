/** @file Tests for `SchemaSearch`. */

import { act, fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import {
  SchemaSearch,
  validateSearchFields,
} from "@/components/Fields/SchemaSearch";
import { renderWithProviders, ThingSchema } from "../../fixtures";

test("folds away until opened, without a search in the URL, then shows its hint", async () => {
  renderWithProviders(
    <SchemaSearch
      schema={ThingSchema}
      fields={["name", "note"]}
      hint="Use * as a wildcard."
    />,
  );

  expect(screen.queryByRole("button", { name: "Search" })).toBeNull();
  fireEvent.click(
    await screen.findByRole("button", { name: "Search Options" }),
  );
  expect(await screen.findByRole("button", { name: "Search" })).toBeDefined();
  expect(screen.getByText("Use * as a wildcard.")).toBeDefined();
});

test("opens on the URL's search, a field per property labelled from the schema, none required", async () => {
  renderWithProviders(
    <SchemaSearch schema={ThingSchema} fields={["name", "note"]} />,
    "/?name=Widget",
  );

  const name = await screen.findByLabelText<HTMLInputElement>("Name");
  expect(name.value).toBe("Widget");
  expect(screen.getByLabelText<HTMLInputElement>("Note").value).toBe("");
  // `ThingSchema` requires a name, but searching never does.
  expect(name.required).toBe(false);
});

test("searching puts the values in the URL, without empty ones, on the first page", async () => {
  const router = renderWithProviders(
    <SchemaSearch schema={ThingSchema} fields={["name", "note"]} />,
    "/?page=3&note=Shiny",
  );

  fireEvent.change(await screen.findByLabelText("Name"), {
    target: { value: "Wid*" },
  });
  fireEvent.change(screen.getByLabelText("Note"), { target: { value: " " } });
  fireEvent.click(screen.getByRole("button", { name: "Search" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({ name: "Wid*" }),
  );
});

test("clearing takes the search out of the URL, keeping the rest, on the first page", async () => {
  const router = renderWithProviders(
    <SchemaSearch schema={ThingSchema} fields={["name", "note"]} />,
    "/?page=3&sort=name&name=Widget",
  );

  fireEvent.click(await screen.findByRole("button", { name: "Clear" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({ sort: "name" }),
  );
  expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe("");
});

test("follows the URL when it changes, as on Back", async () => {
  const router = renderWithProviders(
    <SchemaSearch schema={ThingSchema} fields={["name", "note"]} />,
    "/?name=Widget",
  );
  await screen.findByLabelText("Name");

  act(() => router.history.push("/?name=Gadget"));

  await waitFor(() =>
    expect(screen.getByLabelText<HTMLInputElement>("Name").value).toBe(
      "Gadget",
    ),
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
