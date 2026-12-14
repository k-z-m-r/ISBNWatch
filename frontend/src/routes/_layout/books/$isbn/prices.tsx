/** @file The book's Prices tab: the range of its prices to show. */

import { Button, Field, HStack, Input } from "@chakra-ui/react";
import { createFileRoute, useNavigate } from "@tanstack/react-router";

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

/** A form picking the range of the book's prices to show. */
function BooksIsbnPrices() {
  const { since = defaultSince(), until } = Route.useSearch();
  const navigate = useNavigate({ from: Route.fullPath });
  return (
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
  );
}
