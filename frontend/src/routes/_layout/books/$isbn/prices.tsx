/** @file The book's Prices tab: a chart of its prices at each store over a range of days, and each store's latest price. */

import { Chart, useChart } from "@chakra-ui/charts";
import {
  Button,
  ColorSwatch,
  Field,
  HStack,
  Input,
  Link,
  Stack,
  Table,
  Text,
} from "@chakra-ui/react";
import { useQuery } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import {
  interestsReadInterestsOptions,
  pricesReadPricesOptions,
} from "@/client/@tanstack/react-query.gen";
import type { PricePoint, StoreFront } from "@/client/types.gen";
import { Link as RouterLink } from "@/components/Common/Link";
import { QueryResult } from "@/components/Common/QueryResult";

/** The route for `/books/$isbn/prices`. */
export const Route = createFileRoute("/_layout/books/$isbn/prices")({
  component: BooksIsbnPrices,
  // The range of prices to show, as `?since=2026-01-01&until=2026-03-31`.
  // A date that isn't a day drops that end of the range: see `startOfDay`.
  validateSearch: (
    search: Record<string, unknown>,
  ): { since?: string; until?: string } => ({
    since: search.since as string | undefined,
    until: search.until as string | undefined,
  }),
});

/**
 * Each store's line color, the same on every book. Blue and orange stay apart
 * for colorblind readers too; give a new store a Chakra color unlike these.
 * `.solid` follows the color mode.
 */
const STORE_FRONT_COLORS: Record<StoreFront, string> = {
  "Barnes and Noble": "blue.solid",
  eBay: "orange.solid",
};

/** A moment a price was fetched, with every store's latest price then. */
type Row = Partial<Record<StoreFront, PricePoint>> & { time: number };

/** The newest of a store's prices, or `undefined` if it has none. */
function newest(prices: PricePoint[]): PricePoint | undefined {
  return prices.reduce<PricePoint | undefined>(
    (found, price) =>
      found && Date.parse(found.timestamp) >= Date.parse(price.timestamp)
        ? found
        : price,
    undefined,
  );
}

/** Local midnight at the start of a `YYYY-MM-DD` day, `days` days later. */
function startOfDay(day: string, days = 0): Date {
  const date = new Date(`${day}T00:00`);
  date.setDate(date.getDate() + days);
  return date;
}

/** A price in cents as dollars, such as `1299` as "$12.99". */
function formatCents(cents: number): string {
  return (cents / 100).toLocaleString("en-US", {
    style: "currency",
    currency: "USD",
  });
}

/** A time in full, such as "Mar 14, 2026, 6:00 PM". */
function formatTime(time: number): string {
  return new Date(time).toLocaleString(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  });
}

/**
 * A form picking the range of days, above a chart of the book's prices in it,
 * a line per store, and a table of each store's latest price in it. They load
 * with the default range, and again with each range submitted.
 */
function BooksIsbnPrices() {
  const { isbn } = Route.useParams();
  // Without `?since`, the range starts 90 days ago. `en-CA` writes `YYYY-MM-DD`.
  const ninetyDaysAgo = new Date();
  ninetyDaysAgo.setDate(ninetyDaysAgo.getDate() - 90);
  const { since = ninetyDaysAgo.toLocaleDateString("en-CA"), until } =
    Route.useSearch();
  const navigate = useNavigate({ from: Route.fullPath });
  const query = useQuery(
    pricesReadPricesOptions({
      query: {
        isbn,
        // `toJSON` gives `null` for a date that isn't a day, dropping it.
        since: startOfDay(since).toJSON(),
        // To the end of the day, so the day itself is included.
        until: until && startOfDay(until, 1).toJSON(),
      },
    }),
  );

  // The store fronts the book is tracked at: a book has a handful at most.
  // Until they load, none counts as tracked.
  const interests = useQuery(
    interestsReadInterestsOptions({
      query: { isbn, active: true, limit: 100 },
    }),
  );
  const tracked = new Set(
    interests.data?.items.map((interest) => interest.storeFront),
  );

  const storeFronts = query.data?.storeFronts ?? [];

  // When each store was last checked.
  const lastChecked = new Map(
    storeFronts.map(({ storeFront, prices }) => [
      storeFront,
      Date.parse(newest(prices)?.timestamp ?? ""),
    ]),
  );

  // Every price, oldest first, with its store.
  const timeline = storeFronts
    .flatMap(({ storeFront, prices }) =>
      prices.map((price) => ({ storeFront, price })),
    )
    .sort(
      (a, b) => Date.parse(a.price.timestamp) - Date.parse(b.price.timestamp),
    );

  // A row per price, each with every store's latest price then: a price holds
  // until the store's next check. A store no longer tracked has no next check,
  // so it drops out after its last one.
  const latest: Partial<Record<StoreFront, PricePoint>> = {};
  const rows = timeline.map(({ storeFront, price }): Row => {
    latest[storeFront] = price;
    const time = Date.parse(price.timestamp);

    const row: Row = { time };
    const held = Object.entries(latest) as [StoreFront, PricePoint][];
    for (const [store, heldPrice] of held) {
      const lastCheck = lastChecked.get(store) ?? 0;
      if (tracked.has(store) || time <= lastCheck) {
        row[store] = heldPrice;
      }
    }
    return row;
  });

  // The chart runs to now, or to the end of the range's last day if that's
  // earlier. An `until` that isn't a day is ignored, as the API ignores it.
  const now = Date.now();
  const rangeEnd = until ? startOfDay(until, 1).getTime() : now;
  const end = Math.min(now, Number.isNaN(rangeEnd) ? now : rangeEnd);

  // A last row at the end, holding each tracked store's latest price there,
  // since it holds until the next check.
  const endRow: Row = { time: end };
  const latestPrices = Object.entries(latest) as [StoreFront, PricePoint][];
  for (const [store, price] of latestPrices) {
    if (tracked.has(store)) {
      endRow[store] = price;
    }
  }
  const lastRow = rows.at(-1);
  const holdsAny = Object.keys(endRow).length > 1;
  if (lastRow && end > lastRow.time && holdsAny) {
    rows.push(endRow);
  }

  // Stores no longer tracked with one price: a single point draws no line, so
  // these get a dot.
  const dots = new Set(
    storeFronts
      .filter(
        ({ storeFront, prices }) =>
          prices.length === 1 && !tracked.has(storeFront),
      )
      .map(({ storeFront }) => storeFront),
  );

  // The stores whose lines are hidden, each toggled on its own in the legend.
  const [hidden, setHidden] = useState<StoreFront[]>([]);
  const toggle = (store: StoreFront) =>
    setHidden((stores) =>
      stores.includes(store)
        ? stores.filter((other) => other !== store)
        : [...stores, store],
    );

  const chart = useChart<Row>({
    data: rows,
    series: storeFronts.map(({ storeFront }) => ({
      name: storeFront,
      color: STORE_FRONT_COLORS[storeFront],
    })),
  });

  return (
    <Stack gap={6}>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          const values = new FormData(event.currentTarget);
          // An empty date clears that end of the range.
          navigate({
            search: {
              since: String(values.get("since")) || undefined,
              until: String(values.get("until")) || undefined,
            },
          });
        }}
      >
        <HStack align="flex-end">
          {/* Only as wide as a date, not the whole page. */}
          <Field.Root w="auto">
            <Field.Label>Since</Field.Label>
            <Input name="since" type="date" defaultValue={since} />
          </Field.Root>
          <Field.Root w="auto">
            <Field.Label>Until</Field.Label>
            <Input name="until" type="date" defaultValue={until} />
          </Field.Root>
          <Button type="submit" variant="solid">
            Submit
          </Button>
        </HStack>
      </form>
      <QueryResult query={query}>
        {() =>
          rows.length === 0 ? (
            <Text color="fg.muted">
              No prices yet. Track this book at a store on the{" "}
              <RouterLink to="/books/$isbn/tracking" params={{ isbn }}>
                Tracking
              </RouterLink>{" "}
              tab.
            </Text>
          ) : (
            <>
              <Stack gap={2}>
                {/* Chakra's legend can't hide lines, so this one does. */}
                <HStack gap={3} justify="center" textStyle="sm">
                  {storeFronts.map(({ storeFront }) => (
                    <HStack
                      key={storeFront}
                      as="button"
                      gap={1.5}
                      cursor="pointer"
                      aria-pressed={!hidden.includes(storeFront)}
                      opacity={hidden.includes(storeFront) ? 0.6 : 1}
                      onClick={() => toggle(storeFront)}
                    >
                      <ColorSwatch
                        boxSize={2}
                        value={chart.color(STORE_FRONT_COLORS[storeFront])}
                      />
                      <Text color="fg.muted">{storeFront}</Text>
                    </HStack>
                  ))}
                </HStack>
                <Chart.Root maxH="sm" chart={chart}>
                  {/* `responsive` fills `Chart.Root`, which sizes it. */}
                  <LineChart data={chart.data} responsive>
                    <CartesianGrid vertical={false} />
                    <XAxis
                      dataKey={chart.key("time")}
                      type="number"
                      scale="time"
                      domain={["dataMin", "dataMax"]}
                      tickFormatter={(time: number) =>
                        new Date(time).toLocaleDateString(undefined, {
                          month: "short",
                          day: "numeric",
                        })
                      }
                    />
                    <YAxis tickFormatter={formatCents} />
                    <Tooltip
                      content={({ payload, label }) => {
                        const row: Row | undefined = payload?.[0]?.payload;
                        return (
                          <Chart.Tooltip
                            payload={payload}
                            label={label}
                            labelFormatter={(time) => formatTime(Number(time))}
                            // Each store's total, then its price and shipping.
                            formatter={(
                              totalCents: number,
                              store: StoreFront,
                            ) => {
                              const price = row?.[store];
                              return [
                                price &&
                                  `${formatCents(totalCents)} (${formatCents(price.priceCents)} + ${formatCents(price.shippingCents)} shipping)`,
                                store,
                              ];
                            }}
                          />
                        );
                      }}
                    />
                    {chart.series.map((item) => (
                      <Line
                        key={item.name}
                        // A price holds until the next check.
                        type="stepAfter"
                        name={item.name}
                        // Every series is a store, named after it.
                        dataKey={(row: Row) =>
                          row[item.name as StoreFront]?.totalCents
                        }
                        stroke={chart.color(item.color)}
                        hide={hidden.includes(item.name as StoreFront)}
                        dot={dots.has(item.name as StoreFront)}
                        isAnimationActive={false}
                      />
                    ))}
                  </LineChart>
                </Chart.Root>
              </Stack>
              <Table.Root>
                <Table.Header>
                  <Table.Row>
                    <Table.ColumnHeader>Store</Table.ColumnHeader>
                    <Table.ColumnHeader>Total</Table.ColumnHeader>
                    <Table.ColumnHeader>Price</Table.ColumnHeader>
                    <Table.ColumnHeader>Shipping</Table.ColumnHeader>
                    <Table.ColumnHeader>Checked</Table.ColumnHeader>
                    <Table.ColumnHeader>Listing</Table.ColumnHeader>
                  </Table.Row>
                </Table.Header>
                <Table.Body>
                  {storeFronts.map(({ storeFront, prices }) => {
                    const price = newest(prices);
                    if (price === undefined) {
                      return null;
                    }

                    return (
                      <Table.Row key={storeFront}>
                        <Table.Cell>{storeFront}</Table.Cell>
                        <Table.Cell>{formatCents(price.totalCents)}</Table.Cell>
                        <Table.Cell>{formatCents(price.priceCents)}</Table.Cell>
                        <Table.Cell>
                          {formatCents(price.shippingCents)}
                        </Table.Cell>
                        <Table.Cell>
                          {formatTime(Date.parse(price.timestamp))}
                        </Table.Cell>
                        <Table.Cell>
                          <Link
                            href={price.listingUrl}
                            target="_blank"
                            rel="noopener noreferrer"
                          >
                            Open
                          </Link>
                        </Table.Cell>
                      </Table.Row>
                    );
                  })}
                </Table.Body>
              </Table.Root>
            </>
          )
        }
      </QueryResult>
    </Stack>
  );
}
