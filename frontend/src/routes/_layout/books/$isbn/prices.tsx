/** @file The book's Prices tab: a chart of its prices at each store, over a range of days. */

import { Chart, useChart } from "@chakra-ui/charts";
import {
  Box,
  Button,
  Field,
  HStack,
  Input,
  Stack,
  Stat,
  Text,
} from "@chakra-ui/react";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import {
  CartesianGrid,
  Legend,
  Line,
  LineChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { pricesReadPricesOptions } from "../../../../client/@tanstack/react-query.gen";
import type { PricePoint, StoreFront } from "../../../../client/types.gen";
import { QueryResult } from "../../../../components/Common/QueryResult";

/** The route for `/books/$isbn/prices`. */
export const Route = createFileRoute("/_layout/books/$isbn/prices")({
  component: BooksIsbnPrices,
  // The range of prices to show, as `?since=2026-01-01&until=2026-03-31`.
  validateSearch: (
    search: Record<string, unknown>,
  ): { since?: string; until?: string } => ({
    since: dateParam(search.since),
    until: dateParam(search.until),
  }),
});

/** Each store's line color, the same on every book. */
const STORE_FRONT_COLORS: Record<StoreFront, string> = {
  "Barnes and Noble": "teal.solid",
  eBay: "orange.solid",
};

/** Formats amounts as US dollars, such as `12.99` as "$12.99". */
const dollars = new Intl.NumberFormat("en-US", {
  style: "currency",
  currency: "USD",
});

/** Formats a time as a day on the chart's axis, such as "Mar 14". */
const axisDay = new Intl.DateTimeFormat(undefined, {
  month: "short",
  day: "numeric",
});

/** Formats a time in full for the tooltip, such as "Mar 14, 2026, 6:00 PM". */
const fullTime = new Intl.DateTimeFormat(undefined, {
  dateStyle: "medium",
  timeStyle: "short",
});

/** One price on the chart: when it was fetched, at which store, and its total under the store's name. */
type Row = Partial<Record<StoreFront, number>> & {
  time: number;
  storeFront: StoreFront;
  price: PricePoint;
};

/** A search parameter's day, as `YYYY-MM-DD`, or nothing if it isn't one. */
function dateParam(value: unknown): string | undefined {
  return typeof value === "string" && /^\d{4}-\d{2}-\d{2}$/.test(value)
    ? value
    : undefined;
}

/** The day the prices start from without `?since`: 90 days ago, as `YYYY-MM-DD`. */
function defaultSince(): string {
  const day = new Date();
  day.setDate(day.getDate() - 90);
  const month = String(day.getMonth() + 1).padStart(2, "0");
  const date = String(day.getDate()).padStart(2, "0");
  return `${day.getFullYear()}-${month}-${date}`;
}

/** Local midnight at the start of a `YYYY-MM-DD` day, `days` days later. */
function startOfDay(day: string, days = 0): Date {
  const date = new Date(`${day}T00:00`);
  date.setDate(date.getDate() + days);
  return date;
}

/** A price in cents as dollars, such as `1299` as "$12.99". */
function formatCents(cents: number): string {
  return dollars.format(cents / 100);
}

/**
 * A form picking the range of days, above a chart of the book's prices in it:
 * a line per store. The chart loads with the default range, and again with each
 * range submitted.
 */
function BooksIsbnPrices() {
  const { isbn } = Route.useParams();
  const { since = defaultSince(), until } = Route.useSearch();
  const navigate = useNavigate({ from: Route.fullPath });
  const query = useQuery({
    ...pricesReadPricesOptions({
      query: {
        isbn,
        since: startOfDay(since).toISOString(),
        // To the end of the day, so the day itself is included.
        until: until && startOfDay(until, 1).toISOString(),
      },
    }),
    // Keep showing the last chart while the next range loads.
    placeholderData: keepPreviousData,
  });

  // Every price, oldest first, each under its store's name for its line.
  const rows = (query.data?.storeFronts ?? [])
    .flatMap(({ storeFront, prices }) =>
      prices.map(
        (price) =>
          ({
            time: Date.parse(price.timestamp),
            storeFront,
            price,
            [storeFront]: price.totalCents,
          }) as Row,
      ),
    )
    .sort((a, b) => a.time - b.time);
  const chart = useChart<Row>({
    data: rows,
    series: (query.data?.storeFronts ?? []).map(({ storeFront }) => ({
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
            <Text color="fg.muted">No prices yet</Text>
          ) : (
            <Chart.Root maxH="sm" chart={chart}>
              <LineChart
                data={chart.data}
                // Fill `Chart.Root`, which sizes the chart.
                responsive
                // Open the listing of the price under the mouse.
                onClick={({ activeTooltipIndex }) => {
                  const row = chart.data[Number(activeTooltipIndex)];
                  if (row !== undefined) {
                    window.open(row.price.listingUrl, "_blank", "noopener");
                  }
                }}
              >
                <CartesianGrid
                  stroke={chart.color("border")}
                  vertical={false}
                />
                <XAxis
                  dataKey={chart.key("time")}
                  type="number"
                  scale="time"
                  domain={["dataMin", "dataMax"]}
                  tickFormatter={(time: number) => axisDay.format(time)}
                  stroke={chart.color("border")}
                />
                <YAxis
                  tickFormatter={formatCents}
                  stroke={chart.color("border")}
                />
                <Tooltip
                  content={({ active, payload }) => {
                    const row: Row | undefined = payload?.[0]?.payload;
                    if (!active || row === undefined) {
                      return null;
                    }
                    const { price } = row;
                    return (
                      <Box
                        bg="bg.panel"
                        borderWidth="1px"
                        borderRadius="md"
                        p={3}
                      >
                        <Stat.Root>
                          <Stat.Label>
                            {row.storeFront}, {fullTime.format(row.time)}
                          </Stat.Label>
                          <Stat.ValueText>
                            {formatCents(price.totalCents)}
                          </Stat.ValueText>
                          {/* The total split into the price and the shipping. */}
                          <HStack gap="0.5" h="1.5">
                            <Box
                              h="full"
                              flex={price.priceCents}
                              bg={STORE_FRONT_COLORS[row.storeFront]}
                            />
                            <Box
                              h="full"
                              flex={price.shippingCents}
                              bg="gray.emphasized"
                            />
                          </HStack>
                          <Stat.HelpText>
                            {formatCents(price.priceCents)} +{" "}
                            {formatCents(price.shippingCents)} shipping. Click
                            to open the listing.
                          </Stat.HelpText>
                        </Stat.Root>
                      </Box>
                    );
                  }}
                />
                <Legend content={<Chart.Legend interaction="click" />} />
                {chart.series.map((item) => (
                  <Line
                    key={item.name}
                    // A price holds until the next check.
                    type="stepAfter"
                    dataKey={chart.key(item.name)}
                    stroke={chart.color(item.color)}
                    strokeOpacity={chart.getSeriesOpacity(item.name, 0.2)}
                    connectNulls
                    dot={false}
                    isAnimationActive={false}
                  />
                ))}
              </LineChart>
            </Chart.Root>
          )
        }
      </QueryResult>
    </Stack>
  );
}
