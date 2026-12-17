/** @file Tests for `SchemaTable`. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { SchemaTable } from "@/components/Fields/SchemaTable";
import { apiError, renderWithProviders, ThingSchema } from "../../fixtures";

/** A dummy item of `ThingSchema`. */
const thing = { name: "Widget", note: "Shiny" };

/** Dummy list options, like the generated ones, whose call answers with `queryFn`. */
function thingOptions(queryFn: () => Promise<unknown>) {
  return vi.fn((options: { query: { offset: number; limit: number } }) => ({
    queryKey: ["things", options.query],
    queryFn: queryFn as () => Promise<{
      count: number;
      items: (typeof thing)[];
    }>,
  }));
}

/** Dummy list options answering with `thing`, out of `count` things. */
function countOptions(count: number) {
  return thingOptions(async () => ({
    count,
    items: count === 0 ? [] : [thing],
  }));
}

/** Render a table of `ThingSchema`'s name column, a page at a time from `options`. */
function renderThingTable(
  options: ReturnType<typeof thingOptions>,
  handlers: {
    onRowClick?: (item: typeof thing) => void;
    onRowHover?: (item: typeof thing) => void;
  } = {},
) {
  renderWithProviders(
    <SchemaTable
      schema={ThingSchema}
      fields={["name"]}
      options={options}
      {...handlers}
    />,
  );
}

test("shows a column per chosen property, with the first page's rows", async () => {
  const options = countOptions(1);
  renderThingTable(options);

  expect(await screen.findByText("Widget")).toBeDefined();
  expect(screen.getByText("Name")).toBeDefined();
  expect(screen.queryByText("Shiny")).toBeNull();
  expect(options).toHaveBeenCalledWith({ query: { offset: 0, limit: 20 } });
});

test("passes on a clicked row's item", async () => {
  const onRowClick = vi.fn();
  renderThingTable(countOptions(1), { onRowClick });

  fireEvent.click(await screen.findByText("Widget"));

  expect(onRowClick).toHaveBeenCalledWith(thing);
});

test("passes on a hovered row's item", async () => {
  const onRowHover = vi.fn();
  renderThingTable(countOptions(1), { onRowHover });

  fireEvent.mouseEnter(await screen.findByText("Widget"));

  expect(onRowHover).toHaveBeenCalledWith(thing);
});

test("the pager loads the page it changes to", async () => {
  const options = countOptions(21);
  renderThingTable(options);

  fireEvent.click(await screen.findByRole("button", { name: "Next page" }));

  await waitFor(() =>
    expect(options).toHaveBeenCalledWith({ query: { offset: 20, limit: 20 } }),
  );
});

test("says so when there are no results", async () => {
  renderThingTable(countOptions(0));

  expect(await screen.findByText("No results")).toBeDefined();
});

test("shows the API's reason when the list can't be loaded", async () => {
  renderThingTable(
    thingOptions(async () => {
      throw apiError("Backend down");
    }),
  );

  // On the page, and in a toast.
  await waitFor(() =>
    expect(screen.getAllByText("Backend down")).toHaveLength(2),
  );
});
