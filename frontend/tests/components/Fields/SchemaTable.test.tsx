/** @file Tests for `SchemaTable`. */

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import { AxiosError, type AxiosResponse } from "axios";
import { afterEach, expect, test, vi } from "vitest";
import {
  PER_PAGE,
  SchemaTable,
} from "../../../src/components/Fields/SchemaTable";
import { renderWithChakra, ThingSchema } from "./fixtures";

afterEach(cleanup);

/** A dummy item of `ThingSchema`. */
const thing = { name: "Widget", note: "Shiny" };

/** Render a table of `ThingSchema`'s name column, on page 1 of `count` things. */
function renderThingTable(
  count: number,
  onPageChange: (page: number) => void = () => {},
  onRowClick: (item: typeof thing) => void = () => {},
) {
  const action = vi.fn(async () => ({
    data: { count, items: count === 0 ? [] : [thing] },
  }));
  renderWithChakra(
    <QueryClientProvider client={new QueryClient()}>
      <SchemaTable
        schema={ThingSchema}
        columns={["name"]}
        action={action}
        queryKey={["things"]}
        page={1}
        onPageChange={onPageChange}
        onRowClick={onRowClick}
      />
    </QueryClientProvider>,
  );
  return action;
}

test("shows a column per chosen property, with the page's rows", async () => {
  const action = renderThingTable(1);

  expect(await screen.findByText("Widget")).toBeDefined();
  expect(screen.getByText("Name")).toBeDefined();
  expect(screen.queryByText("Shiny")).toBeNull();
  expect(action).toHaveBeenCalledWith({
    query: { offset: 0, limit: PER_PAGE },
  });
});

test("passes on a clicked row's item", async () => {
  const onRowClick = vi.fn();
  renderThingTable(1, undefined, onRowClick);

  fireEvent.click(await screen.findByText("Widget"));

  expect(onRowClick).toHaveBeenCalledWith(thing);
});

test("passes on the page the pager changes to", async () => {
  const onPageChange = vi.fn();
  renderThingTable(PER_PAGE + 1, onPageChange);

  fireEvent.click(await screen.findByRole("button", { name: "Next page" }));

  await waitFor(() => expect(onPageChange).toHaveBeenCalledWith(2));
});

test("says so when there are no results", async () => {
  renderThingTable(0);

  expect(await screen.findByText("No results")).toBeDefined();
});

/** Render a table of both of `ThingSchema`'s columns, filled by `action`, without retrying it. */
function renderBothColumns(action: () => Promise<{ data: unknown }>) {
  renderWithChakra(
    <QueryClientProvider
      client={
        new QueryClient({ defaultOptions: { queries: { retry: false } } })
      }
    >
      <SchemaTable
        schema={ThingSchema}
        columns={["name", "note"]}
        action={action as never}
        queryKey={["things"]}
        page={1}
        onPageChange={() => {}}
        onRowClick={() => {}}
      />
    </QueryClientProvider>,
  );
}

test("shows the API's reason when the list can't be loaded", async () => {
  renderBothColumns(async () => {
    throw new AxiosError("Request failed", undefined, undefined, null, {
      data: { detail: "Backend down" },
    } as AxiosResponse);
  });

  expect(await screen.findByText("Backend down")).toBeDefined();
});

test("shows lists joined by commas, objects as JSON and missing values as blanks", async () => {
  renderBothColumns(async () => ({
    data: {
      count: 2,
      items: [
        { name: ["a", "b"], note: { x: 1 } },
        { name: "Widget", note: null },
      ],
    },
  }));

  expect(await screen.findByText("a, b")).toBeDefined();
  expect(screen.getByText('{"x":1}')).toBeDefined();
  expect(screen.getByText("Widget").nextElementSibling?.textContent).toBe("");
});
