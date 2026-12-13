/** @file A paginated table built from a generated schema, filled by a generated list call. */

import {
  ButtonGroup,
  IconButton,
  Pagination,
  Stack,
  Table,
  Text,
} from "@chakra-ui/react";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { FiChevronLeft, FiChevronRight } from "react-icons/fi";
import { formatValue } from "../../lib/format";
import { QueryResult } from "../Common/QueryResult";
import type { ObjectSchema, PropertyName } from "./schema";

/** A generated list call that takes a page, such as `BooksService.readBooks`. */
type Action<Item = unknown> = (options: {
  query: { offset: number; limit: number };
}) => Promise<{ data?: { count: number; items: Item[] } }>;

/**
 * A page of an action's results. The client throws on errors, so the call
 * always returns one.
 */
type PageOf<A extends Action> = NonNullable<Awaited<ReturnType<A>>["data"]>;

/** The type of an action's results, such as `BookPublic`. */
type ItemOf<A extends Action> = PageOf<A>["items"][number];

/** The props of `SchemaTable`. */
export type SchemaTableProps<
  Schema extends ObjectSchema,
  A extends Action<Record<PropertyName<Schema>, unknown>>,
> = {
  /** The generated item schema, such as `BookPublicSchema`. */
  schema: Schema;
  /** The properties to show, one column each, in order. */
  columns: PropertyName<Schema>[];
  /** The generated list call to get each page from. */
  action: A;
  /** The React Query key for the list, such as `["books"]`. The page is added to it. */
  queryKey: readonly unknown[];
  /** The number of rows on each page. */
  perPage?: number;
  /** The page to show, counted from 1. */
  page?: number;
  /** Called with the new page when the pager changes it. */
  onPageChange: (page: number) => void;
  /** Called with a row's item when the row is clicked. Rows are only clickable when it's given. */
  onRowClick?: (item: ItemOf<A>) => void;
};

/** A table with a column per chosen property of a schema, a page at a time. */
export function SchemaTable<
  Schema extends ObjectSchema,
  A extends Action<Record<PropertyName<Schema>, unknown>>,
>({
  schema,
  columns,
  action,
  queryKey,
  perPage = 20,
  page = 1,
  onPageChange,
  onRowClick,
}: SchemaTableProps<Schema, A>) {
  const query = useQuery({
    queryKey: [...queryKey, { page, perPage }],
    queryFn: async () =>
      (
        await action({
          query: { offset: (page - 1) * perPage, limit: perPage },
        })
      ).data as PageOf<A>,
    // Keep showing the last page while the next one loads.
    placeholderData: keepPreviousData,
  });

  return (
    <QueryResult query={query}>
      {(data) => {
        if (data.count === 0) {
          return <Text color="fg.muted">No results</Text>;
        }
        return (
          <Stack gap={4} align="flex-start">
            <Table.Root interactive={onRowClick !== undefined}>
              <Table.Header>
                <Table.Row>
                  {columns.map((name) => (
                    <Table.ColumnHeader key={name}>
                      {schema.properties[name].title}
                    </Table.ColumnHeader>
                  ))}
                </Table.Row>
              </Table.Header>
              <Table.Body>
                {data.items.map((item, index) => (
                  <Table.Row
                    // biome-ignore lint/suspicious/noArrayIndexKey: rows have no key the schema guarantees.
                    key={index}
                    cursor={onRowClick && "pointer"}
                    onClick={onRowClick && (() => onRowClick(item))}
                  >
                    {columns.map((name) => (
                      <Table.Cell key={name}>
                        {formatValue(item[name])}
                      </Table.Cell>
                    ))}
                  </Table.Row>
                ))}
              </Table.Body>
            </Table.Root>
            <Pagination.Root
              count={data.count}
              pageSize={perPage}
              page={page}
              onPageChange={(details) => onPageChange(details.page)}
            >
              <ButtonGroup variant="ghost" size="sm">
                <Pagination.PrevTrigger asChild>
                  <IconButton aria-label="Previous page">
                    <FiChevronLeft />
                  </IconButton>
                </Pagination.PrevTrigger>
                <Pagination.Items
                  render={(item) => (
                    <IconButton
                      variant={{ base: "ghost", _selected: "outline" }}
                    >
                      {item.value}
                    </IconButton>
                  )}
                />
                <Pagination.NextTrigger asChild>
                  <IconButton aria-label="Next page">
                    <FiChevronRight />
                  </IconButton>
                </Pagination.NextTrigger>
              </ButtonGroup>
            </Pagination.Root>
          </Stack>
        );
      }}
    </QueryResult>
  );
}
