/** @file Tests for `createQueryClient`'s error toasts. */

import { useMutation, useQuery } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { QueryResult } from "@/components/Common/QueryResult";
import { apiError, renderWithProviders } from "../fixtures";

/** A 422 for one field, as the API sends it. */
const invalid = apiError([{ loc: ["body", "isbn"], msg: "Too short" }]);

/** A Save button whose change fails with `error`, saying "Failed" once it has, or succeeds without one. */
function Change({ error, success }: { error?: Error; success?: string }) {
  const mutation = useMutation({
    mutationFn: () => (error ? Promise.reject(error) : Promise.resolve()),
    meta: { success },
  });
  return (
    <>
      <button type="button" onClick={() => mutation.mutate()}>
        Save
      </button>
      {mutation.isError && <p>Failed</p>}
    </>
  );
}

/** A load that fails with `error`, shown with `QueryResult`, and a Retry button. */
function Load({ queryFn }: { queryFn: () => Promise<never> }) {
  const query = useQuery({ queryKey: ["thing"], queryFn });
  return (
    <>
      <QueryResult query={query}>{() => null}</QueryResult>
      <button type="button" onClick={() => query.refetch()}>
        Retry
      </button>
    </>
  );
}

/** Render `ui` and click its Save button. */
async function save(ui: ReactNode) {
  renderWithProviders(ui);
  fireEvent.click(await screen.findByRole("button", { name: "Save" }));
}

test("a change that succeeds toasts its success message", async () => {
  await save(<Change success="Saved" />);

  expect(await screen.findByText("Saved")).toBeDefined();
});

test("a failed change toasts its reason", async () => {
  await save(<Change error={apiError("Book not found")} />);

  expect(await screen.findByText("Book not found")).toBeDefined();
});

test("a 422 isn't toasted, since its errors belong under a form's fields", async () => {
  await save(<Change error={invalid} />);

  await screen.findByText("Failed");
  expect(screen.queryByText("isbn: Too short")).toBeNull();
});

test("a failed load is toasted, and still shown on the page", async () => {
  renderWithProviders(
    <Load queryFn={() => Promise.reject(apiError("Backend down"))} />,
  );

  await waitFor(() =>
    expect(screen.getAllByText("Backend down")).toHaveLength(2),
  );
});

test("a load failing again replaces its toast", async () => {
  const queryFn = vi.fn(() => Promise.reject(apiError("Backend down")));
  renderWithProviders(<Load queryFn={queryFn} />);
  await waitFor(() =>
    expect(screen.getAllByText("Backend down")).toHaveLength(2),
  );

  fireEvent.click(screen.getByRole("button", { name: "Retry" }));

  await waitFor(() => expect(queryFn).toHaveBeenCalledTimes(2));
  expect(screen.getAllByText("Backend down")).toHaveLength(2);
});
