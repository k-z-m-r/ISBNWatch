/** @file Tests for `PriceChart`. */

import { fireEvent, screen, waitFor } from "@testing-library/react";
import { beforeEach, expect, test, vi } from "vitest";
import type { StoreFront } from "@/client/types.gen";
import { PriceChart } from "@/components/Prices/PriceChart";
import { price, renderWithProviders, storeFronts } from "../../fixtures";

/** When every chart here ends, after all of its prices. */
const end = Date.parse("2026-01-10T00:00:00Z");

/** Both of the dummy prices' stores, as tracked. */
const tracked = new Set<StoreFront>(["Barnes and Noble", "eBay"]);

beforeEach(() => {
  // Recharts measures its container with `clientWidth` and `clientHeight`, but
  // only with a `ResizeObserver`, and jsdom has none, so give it a size.
  vi.stubGlobal(
    "ResizeObserver",
    class {
      observe() {}
      disconnect() {}
    },
  );
  vi.spyOn(HTMLElement.prototype, "clientWidth", "get").mockReturnValue(600);
  vi.spyOn(HTMLElement.prototype, "clientHeight", "get").mockReturnValue(300);
});

/** The lines drawn. */
const lines = () => document.querySelectorAll(".recharts-line-curve");

/** Hover toward the right of the chart, past every price. */
const hoverEnd = () =>
  fireEvent.mouseMove(document.querySelector(".recharts-wrapper") as Element, {
    clientX: 550,
    clientY: 150,
  });

test("hovering shows each store's price and shipping", async () => {
  renderWithProviders(
    <PriceChart storeFronts={storeFronts} tracked={tracked} end={end} />,
  );
  await waitFor(() => expect(lines()).toHaveLength(2));

  // eBay is still tracked, so its one price holds to the end.
  hoverEnd();

  expect(
    await screen.findByText("$15.98 ($11.99 + $3.99 shipping)"),
  ).toBeDefined();
});

test("draws each store's line in its color, its used prices dashed", async () => {
  renderWithProviders(
    <PriceChart
      storeFronts={[
        ...storeFronts,
        {
          storeFront: "eBay",
          condition: "Used",
          prices: [price(499, 399, "2026-01-01T00:00:05Z")],
        },
      ]}
      tracked={tracked}
      end={end}
    />,
  );
  await waitFor(() => expect(lines()).toHaveLength(3));

  expect(
    Array.from(lines(), (line) => [
      line.getAttribute("stroke"),
      line.getAttribute("stroke-dasharray"),
    ]),
  ).toEqual([
    [expect.stringContaining("blue"), null],
    [expect.stringContaining("orange"), null],
    [expect.stringContaining("orange"), "6 4"],
  ]);
});

test("clicking a store in the legend hides its line, and fits the y-axis to the rest", async () => {
  renderWithProviders(
    <PriceChart storeFronts={storeFronts} tracked={tracked} end={end} />,
  );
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
  await waitFor(() => expect(lines()).toHaveLength(1));
  expect(highestTick()).toBeLessThan(15.98);

  fireEvent.click(screen.getByRole("button", { name: "eBay (New)" }));
  await waitFor(() => expect(highestTick()).toBeGreaterThanOrEqual(15.98));
});

test("hiding every line keeps the legend, to show them again", async () => {
  renderWithProviders(
    <PriceChart storeFronts={storeFronts} tracked={tracked} end={end} />,
  );

  fireEvent.click(
    await screen.findByRole("button", { name: "Barnes and Noble (New)" }),
  );
  fireEvent.click(screen.getByRole("button", { name: "eBay (New)" }));

  await waitFor(() => expect(lines()).toHaveLength(0));
  expect(screen.getByRole("button", { name: "eBay (New)" })).toBeDefined();
});

test("a tracked store's line runs from its one price to the end", async () => {
  renderWithProviders(
    <PriceChart
      storeFronts={storeFronts.filter(
        ({ storeFront }) => storeFront === "eBay",
      )}
      tracked={new Set(["eBay"])}
      end={end}
    />,
  );

  // One point alone draws no line: a line needs a second point, at the end.
  await waitFor(() => expect(lines()[0]?.getAttribute("d")).toMatch(/L/));
});

test("a store no longer tracked drops out after its last check, its one price a dot", async () => {
  // eBay's one price is before Barnes and Noble's last, and eBay is untracked.
  renderWithProviders(
    <PriceChart
      storeFronts={storeFronts}
      tracked={new Set(["Barnes and Noble"])}
      end={end}
    />,
  );
  await waitFor(() =>
    expect(document.querySelectorAll(".recharts-line-dot")).toHaveLength(1),
  );

  hoverEnd();

  expect(
    await screen.findByText("$11.99 ($11.99 + $0.00 shipping)"),
  ).toBeDefined();
  expect(screen.queryByText("$15.98 ($11.99 + $3.99 shipping)")).toBeNull();
});
