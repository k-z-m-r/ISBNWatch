/** @file Tests for `QueryResult`. */

import type { UseQueryResult } from "@tanstack/react-query";
import { screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { QueryResult } from "../../../src/components/Common/QueryResult";
import { renderWithProviders } from "../../fixtures";

/**
 * Render a `QueryResult` for a query in the given state, showing its data as
 * text, and wait until it's on the page.
 */
async function renderQuery(state: { data?: string; error: Error | null }) {
  renderWithProviders(
    <>
      <QueryResult query={state as UseQueryResult<string>}>
        {(data) => <p>{data}</p>}
      </QueryResult>
      <p>Rendered</p>
    </>,
  );
  await screen.findByText("Rendered");
}

test("shows the data once there is some", async () => {
  await renderQuery({ data: "Loaded", error: null });

  expect(screen.getByText("Loaded")).toBeDefined();
});

test("shows nothing of the data until there is some", async () => {
  await renderQuery({ error: null });

  expect(screen.queryByText("Loaded")).toBeNull();
});
