/** @file A paginated table built from a generated schema, filled by a generated list call. */

import {
  ButtonGroup,
  IconButton,
  Pagination,
  Spinner,
  Stack,
  Table,
  Text,
} from "@chakra-ui/react";
import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { FiChevronLeft, FiChevronRight } from "react-icons/fi";
import { errorMessage } from "../../lib/errors";
import type { ObjectSchema, PropertyName } from "./schema";

/** The number of rows on each page. */
export const PER_PAGE = 20;

/** A generated list call that takes a page, such as `BooksService.readBooks`. */
type Action<Item> = (options: {
  query: { offset: number; limit: number };
}) => Promise<{ data: { count: number; items: Item[] } }>;

/** A value as text for a cell: empty when missing, lists joined by commas, objects as JSON. */
function formatValue(value: unknown): string {
  if (value === null || value === undefined) {
    return "";
  }
  if (Array.isArray(value)) {
    return value.map(formatValue).join(", ");
  }
  if (typeof value === "object") {
    return JSON.stringify(value);
  }
  return String(value);
}

/** The props of `SchemaTable`. */
export type SchemaTableProps<
  Schema extends ObjectSchema,
  Item extends Record<PropertyName<Schema>, unknown>,
> = {
  /** The generated item schema, such as `BookPublicSchema`. */
  schema: Schema;
  /** The properties to show, one column each, in order. */
  columns: PropertyName<Schema>[];
  /**
   * The generated list call to get each page from, given as throwing, such as
   * `BooksService.readBooks<true>`, so the rows' type can be inferred from it.
   */
  action: Action<Item>;
  /** The React Query key for the list, such as `["books"]`. The page is added to it. */
  queryKey: readonly unknown[];
  /** The page to show, counted from 1. */
  page: number;
  /** Called with the new page when the pager changes it. */
  onPageChange: (page: number) => void;
  /** Called with a row's item when the row is clicked. */
  onRowClick: (item: Item) => void;
};

/** A table with a column per chosen property of a schema, a page at a time. */
export function SchemaTable<
  Schema extends ObjectSchema,
  Item extends Record<PropertyName<Schema>, unknown>,
>({
  schema,
  columns,
  action,
  queryKey,
  page,
  onPageChange,
  onRowClick,
}: SchemaTableProps<Schema, Item>) {
  const { data, error } = useQuery({
    queryKey: [...queryKey, { page }],
    queryFn: async () =>
      (
        await action({
          query: { offset: (page - 1) * PER_PAGE, limit: PER_PAGE },
        })
      ).data,
    // Keep showing the last page while the next one loads.
    placeholderData: keepPreviousData,
  });

  if (error !== null) {
    return <Text color="fg.error">{errorMessage(error)}</Text>;
  }

  if (data === undefined) {
    return <Spinner />;
  }

  if (data.count === 0) {
    return <Text color="fg.muted">No results</Text>;
  }

  return (
    <Stack gap={4} align="flex-start">
      <Table.Root interactive>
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
              cursor="pointer"
              onClick={() => onRowClick(item)}
            >
              {columns.map((name) => (
                <Table.Cell key={name}>{formatValue(item[name])}</Table.Cell>
              ))}
            </Table.Row>
          ))}
        </Table.Body>
      </Table.Root>
      <Pagination.Root
        count={data.count}
        pageSize={PER_PAGE}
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
              <IconButton variant={{ base: "ghost", _selected: "outline" }}>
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
}
