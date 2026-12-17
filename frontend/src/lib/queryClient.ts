/** @file The app's React Query client, which toasts every failed request. */

import { MutationCache, QueryCache, QueryClient } from "@tanstack/react-query";
import { toaster } from "@/components/Common/Toaster";
import { errorMessage, validationErrors } from "@/lib/errors";

declare module "@tanstack/react-query" {
  interface Register {
    /** What a change can say about itself, for the client's error toasts. */
    mutationMeta: {
      /** Whether the change shows a 422's errors under its fields, instead of toasting them. */
      fieldErrors?: boolean;
    };
  }
}

/** Show a failed request's reason as an error toast. A toast with the same `id` is replaced, not stacked. */
function toastError(error: Error, id?: string) {
  toaster.create({ id, type: "error", title: errorMessage(error) });
}

/**
 * A query client that toasts every failed request, except the 422s a form
 * shows under its fields. Its cache handlers run beside each request's own,
 * so no request can turn them off.
 */
export function createQueryClient() {
  return new QueryClient({
    queryCache: new QueryCache({
      // One toast per query: a repeat failure replaces it rather than stacking.
      onError: (error, query) => toastError(error, query.queryHash),
    }),
    mutationCache: new MutationCache({
      onError: (error, _variables, _context, mutation) => {
        if (
          mutation.meta?.fieldErrors &&
          validationErrors(error) !== undefined
        ) {
          return;
        }
        toastError(error);
      },
    }),
  });
}
