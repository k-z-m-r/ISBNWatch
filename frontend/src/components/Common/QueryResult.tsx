/** @file A query's error, a spinner while it loads, or its data. */

import { Spinner } from "@chakra-ui/react";
import type { UseQueryResult } from "@tanstack/react-query";
import type { ReactNode } from "react";
import { ErrorText } from "./ErrorText";

/** The props of `QueryResult`. */
type QueryResultProps<Data> = {
  /** The query to show, as `useQuery` returns it. */
  query: UseQueryResult<Data>;
  /** Renders the query's data once it has some. */
  children: (data: Data) => ReactNode;
};

/** The query's error if it failed, a spinner until it has data, then its data. */
export function QueryResult<Data>({ query, children }: QueryResultProps<Data>) {
  if (query.error !== null) {
    return <ErrorText error={query.error} />;
  }
  if (query.data === undefined) {
    return <Spinner />;
  }
  return children(query.data);
}
