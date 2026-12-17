/** @file Tests for `SchemaForm`. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { SchemaForm } from "@/components/Fields/SchemaForm";
import { apiError, renderWithProviders, ThingSchema } from "../../fixtures";

/** Render a form for `ThingSchema` that sends with `mutationFn`, fill in the name and submit it. */
async function submitThingForm(
  mutationFn: (variables: { body: unknown }) => Promise<unknown>,
  onSuccess: (data: unknown) => void = () => {},
) {
  renderWithProviders(
    <SchemaForm
      schema={ThingSchema}
      mutation={{ mutationFn }}
      onSuccess={onSuccess}
    />,
  );
  fireEvent.change(await screen.findByRole("textbox", { name: /Name/ }), {
    target: { value: "Widget" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));
}

test("sends the values and passes on the response's data", async () => {
  const mutationFn = vi.fn(async (_variables: { body: unknown }) => "saved");
  const onSuccess = vi.fn();

  await submitThingForm(mutationFn, onSuccess);

  await waitFor(() => expect(onSuccess).toHaveBeenCalledWith("saved"));
  expect(mutationFn.mock.calls[0][0]).toEqual({
    body: { name: "Widget", note: "" },
  });
});

test("toasts the API's detail", async () => {
  await submitThingForm(async () => {
    throw apiError("Thing already exists");
  });

  expect(await screen.findByText("Thing already exists")).toBeDefined();
});

test("shows a 422's message under its field, not in a toast", async () => {
  await submitThingForm(async () => {
    throw apiError([{ loc: ["body", "note"], msg: "Note is too long" }]);
  });

  expect(await screen.findByText("Note is too long")).toBeDefined();
  expect(screen.queryByText("note: Note is too long")).toBeNull();
});
