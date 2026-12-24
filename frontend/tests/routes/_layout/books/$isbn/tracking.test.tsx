/** @file Tests for the book's Tracking tab. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { BooksService, InterestsService } from "@/client";
import { apiError, book, mockService, renderAt } from "../../../../fixtures";

// The book's pages load the book first.
beforeEach(() => mockService(BooksService, "readBook", book));

/** A dummy interest of the dummy book, as the API returns it. */
function interest(id: string, storeFront: string, active: boolean) {
  return { id, isbn: book.isbn, storeFront, active };
}

test("ticks each store front whose current interest is active", async () => {
  // Oldest first, as the API lists them: Barnes and Noble's active interest
  // wins over its newer inactive one, and eBay has only inactive ones.
  mockService(InterestsService, "readInterests", {
    count: 4,
    items: [
      interest("1", "Barnes and Noble", true),
      interest("2", "Barnes and Noble", false),
      interest("3", "eBay", false),
      interest("4", "eBay", false),
    ],
  });
  renderAt(`/books/${book.isbn}/tracking`);

  const barnesAndNoble = await screen.findByRole("checkbox", {
    name: "Barnes and Noble",
  });
  const ebay = screen.getByRole("checkbox", { name: "eBay" });

  expect((barnesAndNoble as HTMLInputElement).checked).toBe(true);
  expect((ebay as HTMLInputElement).checked).toBe(false);
});

/**
 * Open the Tracking tab with these interests, click the named store fronts'
 * boxes, then submit. Saves succeed, unless `updateError` is given for turning
 * an interest on or off to fail with.
 */
async function saveAfterClicking(
  interests: ReturnType<typeof interest>[],
  stores: string[],
  updateError?: Error,
) {
  mockService(InterestsService, "readInterests", {
    count: interests.length,
    items: interests,
  });
  if (updateError) {
    vi.spyOn(InterestsService, "updateInterest").mockRejectedValue(updateError);
  } else {
    mockService(InterestsService, "updateInterest", interests[0]);
  }
  mockService(InterestsService, "createInterests", []);
  renderAt(`/books/${book.isbn}/tracking`);
  await screen.findByRole("checkbox", { name: "eBay" });
  for (const store of stores) {
    const box = screen.getByRole("checkbox", { name: store });
    const root = box.closest("[data-state]") as HTMLElement;
    const before = root.dataset.state;
    fireEvent.click(box);
    // The checkbox group updates its state after the click, so wait for it.
    await waitFor(() => expect(root.dataset.state).not.toBe(before));
  }
  fireEvent.click(screen.getByRole("button", { name: "Submit" }));
}

test("unticking a tracked store front turns its interest off", async () => {
  await saveAfterClicking(
    [interest("1", "Barnes and Noble", true)],
    ["Barnes and Noble"],
  );

  await waitFor(() =>
    expect(InterestsService.updateInterest).toHaveBeenCalledWith({
      path: { interest_id: "1" },
      body: { active: false },
    }),
  );
  expect(InterestsService.createInterests).not.toHaveBeenCalled();
});

test("ticking a store front tracked before turns its interest back on", async () => {
  await saveAfterClicking([interest("2", "eBay", false)], ["eBay"]);

  await waitFor(() =>
    expect(InterestsService.updateInterest).toHaveBeenCalledWith({
      path: { interest_id: "2" },
      body: { active: true },
    }),
  );
  expect(InterestsService.createInterests).not.toHaveBeenCalled();
});

test("ticking a store front never tracked creates its interest", async () => {
  await saveAfterClicking([interest("1", "Barnes and Noble", true)], ["eBay"]);

  await waitFor(() =>
    expect(InterestsService.createInterests).toHaveBeenCalledWith({
      body: { isbn: book.isbn, storeFronts: ["eBay"] },
    }),
  );
  expect(InterestsService.updateInterest).not.toHaveBeenCalled();
});

test("saving without changes makes no calls, and says it saved", async () => {
  await saveAfterClicking([interest("1", "Barnes and Noble", true)], []);

  expect(await screen.findByText("Tracking saved")).toBeDefined();
  expect(InterestsService.updateInterest).not.toHaveBeenCalled();
  expect(InterestsService.createInterests).not.toHaveBeenCalled();
});

test("a failed save is toasted, and the tracking reloaded", async () => {
  await saveAfterClicking(
    [interest("1", "Barnes and Noble", true)],
    ["Barnes and Noble"],
    apiError("Interest not found"),
  );

  expect(await screen.findByText("Interest not found")).toBeDefined();
  await waitFor(() =>
    expect(InterestsService.readInterests).toHaveBeenCalledTimes(2),
  );
});
