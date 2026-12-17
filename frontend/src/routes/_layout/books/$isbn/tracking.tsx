/** @file The book's Tracking tab: which store fronts its price is tracked at. */

import { Checkbox, Fieldset } from "@chakra-ui/react";
import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { interestsReadInterestsOptions } from "@/client/@tanstack/react-query.gen";
import { StoreFrontSchema } from "@/client/schemas.gen";
import type { PriceInterestPublic, StoreFront } from "@/client/types.gen";
import { QueryResult } from "@/components/Common/QueryResult";

/** The route for `/books/$isbn/tracking`. */
export const Route = createFileRoute("/_layout/books/$isbn/tracking")({
  component: BooksIsbnTracking,
});

/**
 * Each store front's current interest: its active one, or else its newest. The
 * API lists a store front's interests oldest first, since their IDs are UUIDv7.
 */
function currentInterests(
  interests: PriceInterestPublic[],
): Partial<Record<StoreFront, PriceInterestPublic>> {
  const current: Partial<Record<StoreFront, PriceInterestPublic>> = {};
  for (const interest of interests) {
    if (!current[interest.storeFront]?.active) {
      current[interest.storeFront] = interest;
    }
  }
  return current;
}

/** A checkbox per store front, ticked where the book's price is tracked. */
function BooksIsbnTracking() {
  const { isbn } = Route.useParams();
  // Every interest, active or not: a book has a handful at most.
  const query = useQuery(
    interestsReadInterestsOptions({ query: { isbn, limit: 100 } }),
  );
  const current = currentInterests(query.data?.items ?? []);
  const tracked = StoreFrontSchema.enum.filter(
    (store) => current[store]?.active,
  );

  return (
    <QueryResult query={query}>
      {() => (
        // Keyed on what's saved, so the boxes reset to it after each save.
        <form key={tracked.join()}>
          <Fieldset.Root>
            <Fieldset.Legend>Track prices at</Fieldset.Legend>
            <Checkbox.Group name="storeFronts" defaultValue={tracked}>
              {StoreFrontSchema.enum.map((store) => (
                <Checkbox.Root key={store} value={store}>
                  <Checkbox.HiddenInput />
                  <Checkbox.Control />
                  <Checkbox.Label>{store}</Checkbox.Label>
                </Checkbox.Root>
              ))}
            </Checkbox.Group>
          </Fieldset.Root>
        </form>
      )}
    </QueryResult>
  );
}
