/** @file Tests for `QueryResult`. */

import type { UseQueryResult } from "@tanstack/react-query";
import { cleanup, screen } from "@testing-library/react";
import { afterEach, expect, test } from "vitest";
import { QueryResult } from "../../../src/components/Common/QueryResult";
import { renderWithChakra } from "../Fields/fixtures";

afterEach(cleanup);

/** Render a `QueryResult` for a query in the given state, showing its data as text. */
function renderQuery(state: { data?: string; error: Error | null }) {
  renderWithChakra(
    <QueryResult query={state as UseQueryResult<string>}>
      {(data) => <p>{data}</p>}
    </QueryResult>,
  );
}

test("shows the data once there is some", () => {
  renderQuery({ data: "Loaded", error: null });

  expect(screen.getByText("Loaded")).toBeDefined();
});

test("shows the error when the query failed", () => {
  renderQuery({ error: new Error("Offline") });

  expect(screen.getByText("Offline")).toBeDefined();
});

test("shows a spinner until there is data", () => {
  renderQuery({ error: null });

  expect(screen.queryByText("Loaded")).toBeNull();
  expect(document.querySelector(".chakra-spinner")).not.toBeNull();
});
