/** @file Tests for the book's Prices tab. */

import { fireEvent, screen, waitFor, within } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import { BooksService, InterestsService, PricesService } from "@/client";
import { book, mockService, renderAt } from "../../../../fixtures";

beforeEach(() => {
  // The book's pages load the book first.
  mockService(BooksService, "readBook", book);
  // The book is tracked at both store fronts, unless a test says otherwise.
  mockService(InterestsService, "readInterests", {
    count: 2,
    items: [interest("Barnes and Noble"), interest("eBay")],
  });
});

/** A dummy active interest at `storeFront`, as the API returns it. */
function interest(storeFront: string) {
  return {
    id: storeFront,
    isbn: book.isbn,
    storeFront,
    active: true,
  };
}

/** A dummy price, as the API returns it. */
function price(priceCents: number, shippingCents: number, timestamp: string) {
  return {
    id: timestamp,
    priceCents,
    shippingCents,
    totalCents: priceCents + shippingCents,
    listingUrl: `https://example.com/${timestamp}`,
    timestamp,
  };
}

/** Make `readPrices` answer with two stores: Barnes and Noble's price dropped, eBay's has shipping. */
function mockReadPrices() {
  mockService(PricesService, "readPrices", {
    ...book,
    storeFronts: [
      {
        storeFront: "Barnes and Noble",
        condition: "New",
        prices: [
          price(1299, 0, "2026-01-01T00:00:00Z"),
          price(1199, 0, "2026-01-02T00:00:00Z"),
        ],
      },
      {
        storeFront: "eBay",
        condition: "New",
        prices: [price(1199, 399, "2026-01-01T00:00:05Z")],
      },
    ],
  });
}

/**
 * Give the chart a size to draw at. Recharts measures its container with
 * `clientWidth` and `clientHeight`, but only with a `ResizeObserver`, and jsdom
 * has neither.
 */
function stubChartSize() {
  vi.stubGlobal(
    "ResizeObserver",
    class {
      observe() {}
      disconnect() {}
    },
  );
  vi.spyOn(HTMLElement.prototype, "clientWidth", "get").mockReturnValue(600);
  vi.spyOn(HTMLElement.prototype, "clientHeight", "get").mockReturnValue(300);
}

test("loads the range in the URL, through the end of its last day", async () => {
  mockService(PricesService, "readPrices", { ...book, storeFronts: [] });
  renderAt(`/books/${book.isbn}/prices?since=2026-01-01&until=2026-03-31`);

  await waitFor(() =>
    expect(PricesService.readPrices).toHaveBeenCalledWith(
      expect.objectContaining({
        query: {
          isbn: book.isbn,
          since: new Date("2026-01-01T00:00").toJSON(),
          until: new Date("2026-04-01T00:00").toJSON(),
        },
      }),
    ),
  );
});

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

test("lists each store's latest price, with a link to its listing", async () => {
  mockReadPrices();
  renderAt(`/books/${book.isbn}/prices`);

  const ebay = await screen.findByRole("row", { name: /eBay/ });
  const barnesAndNoble = screen.getByRole("row", { name: /Barnes and Noble/ });

  expect(within(ebay).getByText("$15.98")).toBeDefined();
  expect(within(ebay).getByRole("link").getAttribute("href")).toBe(
    "https://example.com/2026-01-01T00:00:05Z",
  );
  expect(within(barnesAndNoble).getAllByText("$11.99")).toHaveLength(2);
});

test("hovering the chart shows each store's price and shipping", async () => {
  mockReadPrices();
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);
  await screen.findByRole("row", { name: /eBay/ });

  // Toward the right of the chart, past every price. eBay is still tracked, so
  // its one price holds until now.
  const chart = document.querySelector(".recharts-wrapper");
  fireEvent.mouseMove(chart as Element, { clientX: 550, clientY: 150 });

  expect(
    await screen.findByText("$15.98 ($11.99 + $3.99 shipping)"),
  ).toBeDefined();
});

test("draws each store's line in its color", async () => {
  mockReadPrices();
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);

  await waitFor(() =>
    expect(document.querySelectorAll(".recharts-line-curve")).toHaveLength(2),
  );
  const lines = document.querySelectorAll(".recharts-line-curve");
  const strokes = Array.from(lines, (line) => line.getAttribute("stroke"));

  expect(strokes).toEqual([
    expect.stringContaining("blue"),
    expect.stringContaining("orange"),
  ]);
});

test("draws a store's used prices dashed, in the store's color", async () => {
  mockService(PricesService, "readPrices", {
    ...book,
    storeFronts: [
      {
        storeFront: "eBay",
        condition: "New",
        prices: [price(1199, 399, "2026-01-01T00:00:05Z")],
      },
      {
        storeFront: "eBay",
        condition: "Used",
        prices: [price(499, 399, "2026-01-01T00:00:05Z")],
      },
    ],
  });
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);

  // A row per store and condition, saying which condition.
  expect(await screen.findByRole("row", { name: /eBay New/ })).toBeDefined();
  expect(screen.getByRole("row", { name: /eBay Used/ })).toBeDefined();
  expect(screen.getByRole("button", { name: "eBay (Used)" })).toBeDefined();

  await waitFor(() =>
    expect(document.querySelectorAll(".recharts-line-curve")).toHaveLength(2),
  );
  const lines = Array.from(document.querySelectorAll(".recharts-line-curve"));
  expect(lines.map((line) => line.getAttribute("stroke"))).toEqual([
    expect.stringContaining("orange"),
    expect.stringContaining("orange"),
  ]);
  expect(lines.map((line) => line.getAttribute("stroke-dasharray"))).toEqual([
    null,
    "6 4",
  ]);
});

test("clicking stores in the legend hides each one's line", async () => {
  mockReadPrices();
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);
  const lines = () => document.querySelectorAll(".recharts-line-curve");
  await waitFor(() => expect(lines()).toHaveLength(2));

  fireEvent.click(
    screen.getByRole("button", { name: "Barnes and Noble (New)" }),
  );
  await waitFor(() => expect(lines()).toHaveLength(1));

  fireEvent.click(screen.getByRole("button", { name: "eBay (New)" }));
  await waitFor(() => expect(lines()).toHaveLength(0));
});

test("hiding a store's line fits the y-axis to the lines left", async () => {
  mockReadPrices();
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);
  // The y-axis's highest price, in dollars.
  const highestTick = () =>
    Math.max(
      ...Array.from(
        document.querySelectorAll(
          ".recharts-yAxis-tick-labels .recharts-cartesian-axis-tick-value",
        ),
        (tick) => Number(tick.textContent?.replace(/[$,]/g, "")),
      ),
    );
  await waitFor(() => expect(highestTick()).toBeGreaterThanOrEqual(15.98));

  // Barnes and Noble's prices are at most $12.99, under eBay's $15.98.
  fireEvent.click(screen.getByRole("button", { name: "eBay (New)" }));
  await waitFor(() => expect(highestTick()).toBeLessThan(15.98));

  fireEvent.click(screen.getByRole("button", { name: "eBay (New)" }));
  await waitFor(() => expect(highestTick()).toBeGreaterThanOrEqual(15.98));
});

test("hiding every line keeps the legend, to show them again", async () => {
  mockReadPrices();
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);

  fireEvent.click(
    await screen.findByRole("button", { name: "Barnes and Noble (New)" }),
  );
  fireEvent.click(screen.getByRole("button", { name: "eBay (New)" }));

  await waitFor(() =>
    expect(document.querySelectorAll(".recharts-line-curve")).toHaveLength(0),
  );
  expect(screen.getByRole("button", { name: "eBay (New)" })).toBeDefined();
  expect(screen.queryByText(/No prices yet/)).toBeNull();
});

test("a tracked store's line runs from its one price to now", async () => {
  mockService(PricesService, "readPrices", {
    ...book,
    storeFronts: [
      {
        storeFront: "eBay",
        condition: "New",
        prices: [price(1199, 399, "2026-01-01T00:00:05Z")],
      },
    ],
  });
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);
  await screen.findByRole("row", { name: /eBay/ });

  // One point alone draws no line: a line needs a second point, at now.
  await waitFor(() =>
    expect(
      document.querySelector(".recharts-line-curve")?.getAttribute("d"),
    ).toMatch(/L/),
  );
});

test("a store no longer tracked drops out of the chart after its last check", async () => {
  // eBay's one price is before Barnes and Noble's last, and eBay is untracked.
  mockService(InterestsService, "readInterests", {
    count: 1,
    items: [interest("Barnes and Noble")],
  });
  mockReadPrices();
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);
  await screen.findByRole("row", { name: /eBay/ });

  // Toward the right of the chart, past every price.
  const chart = document.querySelector(".recharts-wrapper");
  fireEvent.mouseMove(chart as Element, { clientX: 550, clientY: 150 });

  expect(
    await screen.findByText("$11.99 ($11.99 + $0.00 shipping)"),
  ).toBeDefined();
  expect(screen.queryByText("$15.98 ($11.99 + $3.99 shipping)")).toBeNull();
});

test("a store no longer tracked with one price is a dot", async () => {
  // eBay has one price and is untracked; Barnes and Noble is tracked.
  mockService(InterestsService, "readInterests", {
    count: 1,
    items: [interest("Barnes and Noble")],
  });
  mockReadPrices();
  stubChartSize();
  renderAt(`/books/${book.isbn}/prices`);
  await screen.findByRole("row", { name: /eBay/ });

  await waitFor(() =>
    expect(document.querySelectorAll(".recharts-line-dot")).toHaveLength(1),
  );
});

test("says so when the range has no prices, linking to the Tracking tab", async () => {
  mockService(PricesService, "readPrices", { ...book, storeFronts: [] });
  renderAt(`/books/${book.isbn}/prices`);

  const message = await screen.findByText(/No prices yet/);
  const link = within(message).getByRole("link", { name: "Tracking" });
  expect(link.getAttribute("href")).toBe(`/books/${book.isbn}/tracking`);
});
