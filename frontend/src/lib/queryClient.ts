/** @file The app's React Query client, which toasts each change's success message or failure. */

import { MutationCache, QueryClient } from "@tanstack/react-query";
import { toaster } from "@/components/Common/Toaster";
import { errorMessage, isClientError, validationErrors } from "@/lib/errors";

/**
 * A query client that toasts each failed change, except 422s, whose errors
 * belong under a form's fields. A change that succeeds toasts its
 * `meta.success`, such as `meta: { success: "Book added" }`, if it has one.
 * Failed loads aren't toasted: `QueryResult` shows them where the content
 * would be. The cache handlers run beside each change's own, so no change can
 * turn them off.
 */
export function createQueryClient() {
  return new QueryClient({
    defaultOptions: {
      queries: {
        // Reuse data loaded in the last 30 seconds instead of loading it again,
        // such as a book a route's loader just loaded. Changes still reload
        // what they change, through `invalidateQueries`.
        staleTime: 30_000,
        // Retry what may pass next time, such as a dropped connection or a 5xx,
        // up to React Query's usual 3 times, but not what the API refused.
        retry: (failureCount, error) =>
          failureCount < 3 && !isClientError(error),
      },
    },
    mutationCache: new MutationCache({
      onSuccess: (_data, _variables, _context, mutation) => {
        const success = mutation.meta?.success;
        if (typeof success === "string") {
          toaster.create({ type: "success", title: success });
        }
      },
      onError: (error, _variables, _context, mutation) => {
        if (validationErrors(error) === undefined) {
          toaster.create({
            // Each run of a change has its own ID, so each failure gets a
            // toast. Never pass an `undefined` ID: it overrides the one the
            // toaster would make, and the toast then fails to render.
            id: String(mutation.mutationId),
            type: "error",
            title: errorMessage(error),
          });
        }
      },
    }),
  });
}
