/** @file Tests for `SchemaForm`. */

import { cleanup, fireEvent, screen, waitFor } from "@testing-library/react";
import { AxiosError, type AxiosResponse } from "axios";
import { afterEach, expect, test, vi } from "vitest";
import { SchemaForm } from "../../../src/components/Fields/SchemaForm";
import { renderWithChakra, ThingSchema } from "../../fixtures";

afterEach(cleanup);

/** Render a form for `ThingSchema` that sends to `action`, fill in the name and submit it. */
function submitThingForm(
  action: () => Promise<{ data: unknown }>,
  onSuccess: (data: unknown) => void = () => {},
) {
  renderWithChakra(
    <SchemaForm schema={ThingSchema} action={action} onSuccess={onSuccess} />,
  );
  fireEvent.change(screen.getByRole("textbox", { name: /Name/ }), {
    target: { value: "Widget" },
  });
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));
}

/** An error like the API client throws for a response with this `detail`. */
function apiError(detail: unknown) {
  return new AxiosError("Request failed", undefined, undefined, null, {
    data: { detail },
  } as AxiosResponse);
}

test("sends the values and passes on the response's data", async () => {
  const action = vi.fn(async () => ({ data: "saved" }));
  const onSuccess = vi.fn();

  submitThingForm(action, onSuccess);

  await waitFor(() => expect(onSuccess).toHaveBeenCalledWith("saved"));
  expect(action).toHaveBeenCalledWith({ body: { name: "Widget", note: "" } });
});

test("shows the API's detail", async () => {
  submitThingForm(async () => {
    throw apiError("Thing already exists");
  });

  expect(await screen.findByText("Thing already exists")).toBeDefined();
});

test("shows a 422's message under its field", async () => {
  submitThingForm(async () => {
    throw apiError([{ loc: ["body", "note"], msg: "Note is too long" }]);
  });

  expect(await screen.findByText("Note is too long")).toBeDefined();
});

test("shows other errors' messages", async () => {
  submitThingForm(async () => {
    throw new Error("Network Error");
  });

  expect(await screen.findByText("Network Error")).toBeDefined();
});
