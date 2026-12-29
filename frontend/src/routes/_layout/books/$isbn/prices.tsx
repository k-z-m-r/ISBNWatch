/** @file The book's Prices tab: a chart of its prices at each store in each condition over a range of days, and the latest of each. */

import { Chart, useChart } from "@chakra-ui/charts";
import {
  Box,
  Button,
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
import type {
  Condition,
  PricePoint,
  StoreFront,
  StoreFrontPrices,
} from "@/client/types.gen";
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

/**
 * Each condition's line dashes: new is solid and used dashed, so a store keeps
 * one color in every condition.
 */
const CONDITION_DASHES: Record<Condition, string | undefined> = {
  New: undefined,
  Used: "6 4",
};

/** A series' name: its store front and condition, such as "eBay (Used)". */
type SeriesName = `${StoreFront} (${Condition})`;

/** A series' name, from its store front and condition. */
function seriesName({
  storeFront,
  condition,
}: Pick<StoreFrontPrices, "storeFront" | "condition">): SeriesName {
  return `${storeFront} (${condition})`;
}

/** A moment a price was fetched, with every series' latest price then. */
type Row = Partial<Record<SeriesName, PricePoint>> & { time: number };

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
 * a line per store and condition, and a table of the latest of each in it.
 * They load with the default range, and again with each range submitted.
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

  // A series per store front and condition, named after both.
  const series = (query.data?.storeFronts ?? []).map((group) => ({
    ...group,
    name: seriesName(group),
  }));

  // The series whose lines are hidden, each toggled on its own in the legend.
  const [hidden, setHidden] = useState<SeriesName[]>([]);
  const toggle = (name: SeriesName) =>
    setHidden((names) =>
      names.includes(name)
        ? names.filter((other) => other !== name)
        : [...names, name],
    );

  // The chart is built from the series shown only, so its axes fit them.
  const visible = series.filter(({ name }) => !hidden.includes(name));

  // The series at tracked store fronts, which are still checked.
  const trackedSeries = new Set(
    series
      .filter(({ storeFront }) => tracked.has(storeFront))
      .map(({ name }) => name),
  );

  // When each series was last checked.
  const lastChecked = new Map(
    visible.map(({ name, prices }) => [
      name,
      Date.parse(newest(prices)?.timestamp ?? ""),
    ]),
  );

  // Every price, oldest first, with its series.
  const timeline = visible
    .flatMap(({ name, prices }) => prices.map((price) => ({ name, price })))
    .sort(
      (a, b) => Date.parse(a.price.timestamp) - Date.parse(b.price.timestamp),
    );

  // A row per price, each with every series' latest price then: a price holds
  // until the series' next check. A series no longer tracked has no next
  // check, so it drops out after its last one.
  const latest: Partial<Record<SeriesName, PricePoint>> = {};
  const rows = timeline.map(({ name, price }): Row => {
    latest[name] = price;
    const time = Date.parse(price.timestamp);

    const row: Row = { time };
    const held = Object.entries(latest) as [SeriesName, PricePoint][];
    for (const [heldName, heldPrice] of held) {
      const lastCheck = lastChecked.get(heldName) ?? 0;
      if (trackedSeries.has(heldName) || time <= lastCheck) {
        row[heldName] = heldPrice;
      }
    }
    return row;
  });

  // The chart runs to now, or to the end of the range's last day if that's
  // earlier. An `until` that isn't a day is ignored, as the API ignores it.
  const now = Date.now();
  const rangeEnd = until ? startOfDay(until, 1).getTime() : now;
  const end = Math.min(now, Number.isNaN(rangeEnd) ? now : rangeEnd);

  // A last row at the end, holding each tracked series' latest price there,
  // since it holds until the next check.
  const endRow: Row = { time: end };
  const latestPrices = Object.entries(latest) as [SeriesName, PricePoint][];
  for (const [name, price] of latestPrices) {
    if (trackedSeries.has(name)) {
      endRow[name] = price;
    }
  }
  const lastRow = rows.at(-1);
  const holdsAny = Object.keys(endRow).length > 1;
  if (lastRow && end > lastRow.time && holdsAny) {
    rows.push(endRow);
  }

  // Series no longer tracked with one price: a single point draws no line, so
  // these get a dot.
  const dots = new Set(
    visible
      .filter(
        ({ name, prices }) => prices.length === 1 && !trackedSeries.has(name),
      )
      .map(({ name }) => name),
  );

  const chart = useChart<Row>({
    data: rows,
    series: visible.map(({ name, storeFront }) => ({
      name,
      color: STORE_FRONT_COLORS[storeFront],
    })),
  });

  // Each series' dashes, by name.
  const dashes = new Map(
    visible.map(({ name, condition }) => [name, CONDITION_DASHES[condition]]),
  );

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
          // With every line hidden there are no rows, but the legend stays, to
          // show them again.
          series.length === 0 ? (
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
                  {series.map(({ name, storeFront, condition }) => (
                    <HStack
                      key={name}
                      as="button"
                      gap={1.5}
                      cursor="pointer"
                      aria-pressed={!hidden.includes(name)}
                      opacity={hidden.includes(name) ? 0.6 : 1}
                      onClick={() => toggle(name)}
                    >
                      {/* A short stretch of the line, dashed like it. */}
                      <Box
                        w={4}
                        borderTopWidth={2}
                        borderStyle={
                          CONDITION_DASHES[condition] ? "dashed" : "solid"
                        }
                        borderColor={chart.color(
                          STORE_FRONT_COLORS[storeFront],
                        )}
                      />
                      <Text color="fg.muted">{name}</Text>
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
                            // Each series' total, then its price and shipping.
                            formatter={(
                              totalCents: number,
                              name: SeriesName,
                            ) => {
                              const price = row?.[name];
                              return [
                                price &&
                                  `${formatCents(totalCents)} (${formatCents(price.priceCents)} + ${formatCents(price.shippingCents)} shipping)`,
                                name,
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
                        // Every series is named after its store and condition.
                        dataKey={(row: Row) =>
                          row[item.name as SeriesName]?.totalCents
                        }
                        stroke={chart.color(item.color)}
                        strokeDasharray={dashes.get(item.name as SeriesName)}
                        dot={dots.has(item.name as SeriesName)}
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
                    <Table.ColumnHeader>Condition</Table.ColumnHeader>
                    <Table.ColumnHeader>Total</Table.ColumnHeader>
                    <Table.ColumnHeader>Price</Table.ColumnHeader>
                    <Table.ColumnHeader>Shipping</Table.ColumnHeader>
                    <Table.ColumnHeader>Checked</Table.ColumnHeader>
                    <Table.ColumnHeader>Listing</Table.ColumnHeader>
                  </Table.Row>
                </Table.Header>
                <Table.Body>
                  {series.map(({ name, storeFront, condition, prices }) => {
                    const price = newest(prices);
                    if (price === undefined) {
                      return null;
                    }

                    return (
                      <Table.Row key={name}>
                        <Table.Cell>{storeFront}</Table.Cell>
                        <Table.Cell>{condition}</Table.Cell>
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
