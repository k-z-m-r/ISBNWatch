/** @file Tests for `createQueryClient`'s error toasts. */

import { useMutation, useQuery } from "@tanstack/react-query";
import { AxiosError, type AxiosResponse } from "axios";
import type { ReactNode } from "react";
import { fireEvent, screen } from "@testing-library/react";
import { expect, test } from "vitest";
import { QueryResult } from "@/components/Common/QueryResult";
import { createQueryClient } from "@/lib/queryClient";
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

/** A load that fails with `error`, shown with `QueryResult`. */
function Load({ error }: { error: Error }) {
  const query = useQuery({
    queryKey: ["thing"],
    queryFn: () => Promise.reject(error),
  });
  return <QueryResult query={query}>{() => null}</QueryResult>;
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

test("a failed load isn't toasted, only shown on the page", async () => {
  renderWithProviders(<Load error={apiError("Backend down")} />);

  // `findByText` fails if the text shows twice, as it would with a toast.
  expect(await screen.findByText("Backend down")).toBeDefined();
});

test("a load is retried after a network error, but not after a 4xx", () => {
  const retry = createQueryClient().getDefaultOptions().queries?.retry;
  const notFound = new AxiosError(
    "Request failed",
    undefined,
    undefined,
    null,
    {
      status: 404,
      data: { detail: "Book not found" },
    } as AxiosResponse,
  );

  expect(
    typeof retry === "function" && retry(0, new Error("Network Error")),
  ).toBe(true);
  expect(typeof retry === "function" && retry(0, notFound)).toBe(false);
});
