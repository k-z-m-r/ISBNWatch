/** @file Tests for `SchemaTable`. */

import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import { AxiosError, type AxiosResponse } from "axios";
import { afterEach, expect, test, vi } from "vitest";
import {
  SchemaTable,
  type SchemaTableProps,
} from "../../../src/components/Fields/SchemaTable";
import { renderWithChakra, ThingSchema } from "./fixtures";

afterEach(cleanup);

/** A dummy item of `ThingSchema`. */
const thing = { name: "Widget", note: "Shiny" };

/** A dummy list call with one page of `count` things. */
type ThingAction = () => Promise<{
  data: { count: number; items: (typeof thing)[] };
}>;

/** A dummy list call answering with `thing`, out of `count` things. */
function thingAction(count: number) {
  return vi.fn<ThingAction>(async () => ({
    data: { count, items: count === 0 ? [] : [thing] },
  }));
}

/** Render a table of `ThingSchema`'s name column, without retrying failed calls. */
function renderThingTable(
  props: Partial<SchemaTableProps<typeof ThingSchema, ThingAction>> &
    Pick<SchemaTableProps<typeof ThingSchema, ThingAction>, "action">,
) {
  renderWithChakra(
    <QueryClientProvider
      client={
        new QueryClient({ defaultOptions: { queries: { retry: false } } })
      }
    >
      <SchemaTable
        schema={ThingSchema}
        columns={["name"]}
        queryKey={["things"]}
        {...props}
      />
    </QueryClientProvider>,
  );
}

test("shows a column per chosen property, with the first page's rows", async () => {
  const action = thingAction(1);
  renderThingTable({ action });

  expect(await screen.findByText("Widget")).toBeDefined();
  expect(screen.getByText("Name")).toBeDefined();
  expect(screen.queryByText("Shiny")).toBeNull();
  expect(action).toHaveBeenCalledWith({ query: { offset: 0, limit: 20 } });
});

test("passes on a clicked row's item", async () => {
  const onRowClick = vi.fn();
  renderThingTable({ action: thingAction(1), onRowClick });

  fireEvent.click(await screen.findByText("Widget"));

  expect(onRowClick).toHaveBeenCalledWith(thing);
});

test("passes on the page the pager changes to", async () => {
  const onPageChange = vi.fn();
  renderThingTable({ action: thingAction(21), page: 1, onPageChange });

  fireEvent.click(await screen.findByRole("button", { name: "Next page" }));

  await waitFor(() => expect(onPageChange).toHaveBeenCalledWith(2));
});

test("keeps its own page when not given one", async () => {
  const action = thingAction(2);
  renderThingTable({ action, perPage: 1 });

  fireEvent.click(await screen.findByRole("button", { name: "Next page" }));

  await waitFor(() =>
    expect(action).toHaveBeenCalledWith({ query: { offset: 1, limit: 1 } }),
  );
});

test("says so when there are no results", async () => {
  renderThingTable({ action: thingAction(0) });

  expect(await screen.findByText("No results")).toBeDefined();
});

test("shows the API's reason when the list can't be loaded", async () => {
  renderThingTable({
    action: async () => {
      throw new AxiosError("Request failed", undefined, undefined, null, {
        data: { detail: "Backend down" },
      } as AxiosResponse);
    },
  });

  expect(await screen.findByText("Backend down")).toBeDefined();
});
