/** @file Tests for the book's Prices tab. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import { book, renderAt } from "../../../../fixtures";

test("submitting the range puts it in the URL", async () => {
  const router = renderAt(`/books/${book.isbn}/prices`);

  fireEvent.change(await screen.findByLabelText("Since"), {
    target: { value: "2026-01-01" },
  });
  fireEvent.change(screen.getByLabelText("Until"), {
    target: { value: "2026-03-31" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));

  await waitFor(() =>
    expect(router.state.location.search).toEqual({
      since: "2026-01-01",
      until: "2026-03-31",
    }),
  );
});
