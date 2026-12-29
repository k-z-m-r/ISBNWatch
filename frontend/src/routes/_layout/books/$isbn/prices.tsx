/** @file The book's Prices tab: a chart of its prices at each store in each condition over a range of days, and the latest of each. */

import {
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
import {
  interestsReadInterestsOptions,
  pricesReadPricesOptions,
} from "@/client/@tanstack/react-query.gen";
import { Link as RouterLink } from "@/components/Common/Link";
import { QueryResult } from "@/components/Common/QueryResult";
import { PriceChart } from "@/components/Prices/PriceChart";
import { formatCents, formatTime } from "@/lib/format";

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

/** Local midnight at the start of a `YYYY-MM-DD` day, `days` days later. */
function startOfDay(day: string, days = 0): Date {
  const date = new Date(`${day}T00:00`);
  date.setDate(date.getDate() + days);
  return date;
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

  // The chart runs to now, or to the end of the range's last day if that's
  // earlier. An `until` that isn't a day is ignored, as the API ignores it.
  const now = Date.now();
  const rangeEnd = until ? startOfDay(until, 1).getTime() : now;
  const end = Math.min(now, Number.isNaN(rangeEnd) ? now : rangeEnd);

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
        {({ storeFronts }) =>
          storeFronts.length === 0 ? (
            <Text color="fg.muted">
              No prices yet. Track this book at a store on the{" "}
              <RouterLink to="/books/$isbn/tracking" params={{ isbn }}>
                Tracking
              </RouterLink>{" "}
              tab.
            </Text>
          ) : (
            <>
              <PriceChart
                storeFronts={storeFronts}
                tracked={tracked}
                end={end}
              />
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
                  {storeFronts.map(({ storeFront, condition, prices }) => {
                    // The API sends each store's prices oldest first.
                    const price = prices.at(-1);
                    if (price === undefined) {
                      return null;
                    }

                    return (
                      <Table.Row key={`${storeFront} ${condition}`}>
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
