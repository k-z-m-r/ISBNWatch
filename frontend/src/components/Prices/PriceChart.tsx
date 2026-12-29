/** @file A chart of a book's prices, a line per store front and condition, with a legend that hides each line. */

import { Chart, useChart } from "@chakra-ui/charts";
import { Box, HStack, Stack, Text } from "@chakra-ui/react";
import { useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import type {
  Condition,
  PricePoint,
  StoreFront,
  StoreFrontPrices,
} from "@/client/types.gen";
import { formatCents, formatTime } from "@/lib/format";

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

/** A line's name: its store front and condition, such as "eBay (Used)". */
type LineName = `${StoreFront} (${Condition})`;

/** A moment a price was fetched, with every line's latest price then. */
type Row = Partial<Record<LineName, PricePoint>> & { time: number };

/** The props of `PriceChart`. */
type PriceChartProps = {
  /** The book's prices, grouped by store front and condition, oldest first. */
  storeFronts: StoreFrontPrices[];
  /** The store fronts the book is tracked at, which are still checked. */
  tracked: Set<StoreFront>;
  /** When the chart ends, in milliseconds since 1970. */
  end: number;
};

/**
 * A step line per store front and condition, since a price holds until the
 * next check, above a legend whose entries hide and show each line. The axes
 * fit the lines shown.
 */
export function PriceChart({ storeFronts, tracked, end }: PriceChartProps) {
  // The lines hidden in the legend, each toggled on its own.
  const [hidden, setHidden] = useState<LineName[]>([]);
  const toggle = (name: LineName) =>
    setHidden((names) =>
      names.includes(name)
        ? names.filter((other) => other !== name)
        : [...names, name],
    );

  // A line per store front and condition. A store no longer tracked isn't
  // checked again, so its line ends at its last check.
  const lines = storeFronts.map((group) => ({
    ...group,
    name: `${group.storeFront} (${group.condition})` as const,
    checked: tracked.has(group.storeFront),
    lastCheck: Date.parse(group.prices.at(-1)?.timestamp ?? ""),
  }));

  // The chart is built from the lines shown only, so its axes fit them.
  const visible = lines.filter(({ name }) => !hidden.includes(name));

  // A row per price, oldest first, with every line's latest price then. A
  // price holds until its line's next check, so a line no longer checked drops
  // out after its last.
  const latest = new Map<(typeof lines)[number], PricePoint>();
  const rows = visible
    .flatMap((line) => line.prices.map((price) => ({ line, price })))
    .sort(
      (a, b) => Date.parse(a.price.timestamp) - Date.parse(b.price.timestamp),
    )
    .map(({ line, price }): Row => {
      latest.set(line, price);
      const time = Date.parse(price.timestamp);

      const row: Row = { time };
      for (const [held, heldPrice] of latest) {
        if (held.checked || time <= held.lastCheck) {
          row[held.name] = heldPrice;
        }
      }
      return row;
    });

  // A last row at the end, if any checked line's latest price holds there.
  const endRow: Row = { time: end };
  for (const [held, heldPrice] of latest) {
    if (held.checked) {
      endRow[held.name] = heldPrice;
    }
  }
  if (end > (rows.at(-1)?.time ?? end) && Object.keys(endRow).length > 1) {
    rows.push(endRow);
  }

  const chart = useChart<Row>({
    data: rows,
    series: visible.map(({ name, storeFront }) => ({
      name,
      color: STORE_FRONT_COLORS[storeFront],
    })),
  });

  return (
    <Stack gap={2}>
      {/* Chakra's legend can't hide lines, so this one does. */}
      <HStack gap={3} justify="center" textStyle="sm">
        {lines.map(({ name, storeFront, condition }) => (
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
              borderStyle={CONDITION_DASHES[condition] ? "dashed" : "solid"}
              borderColor={chart.color(STORE_FRONT_COLORS[storeFront])}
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
                  // Each line's total, then its price and shipping.
                  formatter={(totalCents: number, name: LineName) => {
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
          {visible.map(({ name, storeFront, condition, prices, checked }) => (
            <Line
              key={name}
              type="stepAfter"
              name={name}
              dataKey={(row: Row) => row[name]?.totalCents}
              stroke={chart.color(STORE_FRONT_COLORS[storeFront])}
              strokeDasharray={CONDITION_DASHES[condition]}
              // One price draws no line unless it holds to the end, so a store
              // no longer tracked with one price gets a dot.
              dot={prices.length === 1 && !checked}
              isAnimationActive={false}
            />
          ))}
        </LineChart>
      </Chart.Root>
    </Stack>
  );
}
