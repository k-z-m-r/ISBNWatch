/** @file Tests for `SchemaTable`. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import type { LinkOptions } from "@tanstack/react-router";
import { expect, test, vi } from "vitest";
import { SchemaTable } from "@/components/Fields/SchemaTable";
import { apiError, renderWithProviders, ThingSchema } from "../../fixtures";

/** A dummy item of `ThingSchema`. */
const thing = { id: "1", name: "Widget", note: "Shiny" };

/** The query a list call gets: its page, and the columns to sort by. */
type ListQuery = { offset: number; limit: number; sort: string[] };

/** Dummy list options, like the generated ones, whose call answers with `queryFn`. */
function thingOptions(queryFn: () => Promise<unknown>) {
  return vi.fn((options: { query: ListQuery }) => ({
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

/** Render a table of `ThingSchema`'s name column, a page at a time from `options`, at `path`, and return its router. */
function renderThingTable(
  options: ReturnType<typeof thingOptions>,
  handlers: {
    link?: (item: typeof thing) => LinkOptions;
    onRowHover?: (item: typeof thing) => void;
  } = {},
  path = "/",
) {
  return renderWithProviders(
    <SchemaTable
      schema={ThingSchema}
      fields={["name"]}
      options={options}
      defaultLimit={20}
      defaultSort={["name"]}
      {...handlers}
    />,
    path,
  );
}

test("shows a column per chosen property, with the first page's rows", async () => {
  const options = countOptions(1);
  renderThingTable(options);

  expect(await screen.findByText("Widget")).toBeDefined();
  expect(screen.getByText("Name")).toBeDefined();
  expect(screen.queryByText("Shiny")).toBeNull();
  expect(options).toHaveBeenCalledWith({
    query: { offset: 0, limit: 20, sort: ["name"] },
  });
});

test("links each row's first cell to its item's page, and so does clicking the row", async () => {
  const router = renderThingTable(countOptions(1), {
    link: (item) => ({ to: "/", hash: item.name }),
  });

  const link = await screen.findByRole("link", { name: "Widget" });
  expect(link.getAttribute("href")).toBe("/#Widget");
  fireEvent.click(link.closest("tr") as HTMLElement);

  await waitFor(() => expect(router.state.location.hash).toBe("Widget"));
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
    expect(options).toHaveBeenCalledWith({
      query: { offset: 20, limit: 20, sort: ["name"] },
    }),
  );
});

test("a page past the end goes to the last page, in place of the URL", async () => {
  const options = countOptions(21);
  const router = renderThingTable(options, {}, "/?page=99");

  await waitFor(() =>
    expect(options).toHaveBeenCalledWith({
      query: { offset: 20, limit: 20, sort: ["name"] },
    }),
  );
  expect(router.state.location.search).toEqual({ page: 2 });
  expect(router.history.length).toBe(1);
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

  expect(await screen.findByText("Backend down")).toBeDefined();
});
