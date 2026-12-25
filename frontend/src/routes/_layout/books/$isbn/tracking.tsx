/** @file The book's Tracking tab: which store fronts its price is tracked at, and saving them. */

import { Button, Checkbox, Fieldset, Stack } from "@chakra-ui/react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { InterestsService } from "@/client";
import {
  interestsReadInterestsOptions,
  interestsReadInterestsQueryKey,
} from "@/client/@tanstack/react-query.gen";
import { StoreFrontSchema } from "@/client/schemas.gen";
import type { PriceInterestPublic, StoreFront } from "@/client/types.gen";
import { QueryResult } from "@/components/Common/QueryResult";

/** The route for `/books/$isbn/tracking`. */
export const Route = createFileRoute("/_layout/books/$isbn/tracking")({
  component: BooksIsbnTracking,
});

/**
 * Each store front's current interest: its active one, or else its newest. The
 * interests come sorted by ID, so oldest first, since their IDs are UUIDv7.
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

/**
 * A checkbox per store front, ticked where the book's price is tracked. Saving
 * makes the book's interests match the boxes, then reloads them.
 */
function BooksIsbnTracking() {
  const { isbn } = Route.useParams();
  // Every interest, active or not: a book has a handful at most.
  const query = useQuery(
    interestsReadInterestsOptions({
      query: { isbn, limit: 100, sort: ["id"] },
    }),
  );
  const current = currentInterests(query.data?.items ?? []);
  const tracked = StoreFrontSchema.enum.filter(
    (store) => current[store]?.active,
  );
  const queryClient = useQueryClient();
  const save = useMutation({
    mutationFn: async (checked: StoreFront[]) => {
      for (const store of StoreFrontSchema.enum) {
        const interest = current[store];
        const active = checked.includes(store);
        if (interest && interest.active !== active) {
          // Reuse the store front's interest, turning it on or off.
          await InterestsService.updateInterest({
            path: { interest_id: interest.id },
            body: { active },
          });
        }
      }
      // Ticked store fronts never tracked before get new interests.
      const created = checked.filter((store) => current[store] === undefined);
      if (created.length > 0) {
        await InterestsService.createInterests({
          body: { isbn, storeFronts: created },
        });
      }
    },
    meta: { success: "Tracking saved" },
    // Reload even after a failure, so the boxes show what was saved.
    onSettled: () =>
      queryClient.invalidateQueries({
        queryKey: interestsReadInterestsQueryKey(),
      }),
  });

  return (
    <QueryResult query={query}>
      {() => (
        // Keyed on what's saved, so the boxes reset to it after each save.
        <form
          key={tracked.join()}
          onSubmit={(event) => {
            event.preventDefault();
            const values = new FormData(event.currentTarget);
            save.mutate(values.getAll("storeFronts") as StoreFront[]);
          }}
        >
          <Stack gap={4} align="flex-start">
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
            <Button type="submit" variant="solid" loading={save.isPending}>
              Submit
            </Button>
          </Stack>
        </form>
      )}
    </QueryResult>
  );
}
