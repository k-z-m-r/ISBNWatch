/** @file Tests for `SchemaForm`. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { expect, test, vi } from "vitest";
import { SchemaForm } from "../../../src/components/Fields/SchemaForm";
import { apiError, renderWithProviders, ThingSchema } from "../../fixtures";

/** Render a form for `ThingSchema` that sends to `action`, fill in the name and submit it. */
async function submitThingForm(
  action: () => Promise<{ data: unknown }>,
  onSuccess: (data: unknown) => void = () => {},
) {
  renderWithProviders(
    <SchemaForm schema={ThingSchema} action={action} onSuccess={onSuccess} />,
  );
  fireEvent.change(await screen.findByRole("textbox", { name: /Name/ }), {
    target: { value: "Widget" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));
}

test("sends the values and passes on the response's data", async () => {
  const action = vi.fn(async () => ({ data: "saved" }));
  const onSuccess = vi.fn();

  await submitThingForm(action, onSuccess);

  await waitFor(() => expect(onSuccess).toHaveBeenCalledWith("saved"));
  expect(action).toHaveBeenCalledWith({ body: { name: "Widget", note: "" } });
});

test("shows the API's detail", async () => {
  await submitThingForm(async () => {
    throw apiError("Thing already exists");
  });

  expect(await screen.findByText("Thing already exists")).toBeDefined();
});

test("shows a 422's message under its field", async () => {
  await submitThingForm(async () => {
    throw apiError([{ loc: ["body", "note"], msg: "Note is too long" }]);
  });

  expect(await screen.findByText("Note is too long")).toBeDefined();
});

test("shows other errors' messages", async () => {
  await submitThingForm(async () => {
    throw new Error("Network Error");
  });

  expect(await screen.findByText("Network Error")).toBeDefined();
});
