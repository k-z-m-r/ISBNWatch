/** @file The app's React Query client, which toasts every failed request, and each change's success message. */

import { MutationCache, QueryCache, QueryClient } from "@tanstack/react-query";
import { toaster } from "@/components/Common/Toaster";
import { errorMessage, validationErrors } from "@/lib/errors";

/** Show a failed request's reason as an error toast. A toast with the same `id` is replaced, not stacked. */
function toastError(error: Error, id?: string) {
  toaster.create({ id, type: "error", title: errorMessage(error) });
}

/**
 * A query client that toasts every failed request, except 422s, whose errors
 * belong under a form's fields. A change that succeeds toasts its
 * `meta.success`, such as `meta: { success: "Book added" }`, if it has one.
 * Its cache handlers run beside each request's own, so no request can turn
 * them off.
 */
export function createQueryClient() {
  return new QueryClient({
    queryCache: new QueryCache({
      // One toast per query: a repeat failure replaces it rather than stacking.
      onError: (error, query) => toastError(error, query.queryHash),
    }),
    mutationCache: new MutationCache({
      onSuccess: (_data, _variables, _context, mutation) => {
        const success = mutation.meta?.success;
        if (typeof success === "string") {
          toaster.create({ type: "success", title: success });
        }
      },
      onError: (error) => {
        if (validationErrors(error) === undefined) {
          toastError(error);
        }
      },
    }),
  });
}
