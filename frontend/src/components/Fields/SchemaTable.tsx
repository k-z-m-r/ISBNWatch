/** @file A paginated table built from a generated schema, filled by a generated list call. */

import {
  ButtonGroup,
  IconButton,
  Pagination,
  Stack,
  Table,
  Text,
} from "@chakra-ui/react";
import {
  keepPreviousData,
  type QueryFunction,
  type QueryKey,
  type SkipToken,
  useQuery,
} from "@tanstack/react-query";
import {
  type LinkOptions,
  useNavigate,
  useSearch,
} from "@tanstack/react-router";
import { useEffect } from "react";
import { FiChevronLeft, FiChevronRight } from "react-icons/fi";
import { formatValue } from "@/lib/format";
import { Link } from "@/components/Common/Link";
import { QueryResult } from "@/components/Common/QueryResult";
import type { ObjectSchema, PropertyName } from "./schema";

/** The number of rows on each page. */
const PER_PAGE = 20;

/**
 * Reads the table's page from the URL, as `?page=2`, for a route's
 * `validateSearch`. Without it, the table starts on page 1.
 */
export function validatePageSearch(search: Record<string, unknown>): {
  page?: number;
} {
  return { page: Number(search.page) || undefined };
}

/** A page of a list call's results, such as `Paginated[BookPublic]`. */
type Page<Item> = { count: number; items: Item[] };

/** A generated list call's query options, such as `booksReadBooksOptions`. */
type ListOptions<Item> = (options: {
  query: { offset: number; limit: number };
}) => {
  queryKey: QueryKey;
  // biome-ignore lint/suspicious/noExplicitAny: each list call types its own key.
  queryFn?: QueryFunction<Page<Item>, any> | SkipToken;
};

/** The props of `SchemaTable`. */
export type SchemaTableProps<
  Schema extends ObjectSchema,
  Item extends Record<PropertyName<Schema>, unknown>,
> = {
  /** The generated item schema, such as `BookPublicSchema`. */
  schema: Schema;
  /** The properties to show, one column each, in order. */
  fields: PropertyName<Schema>[];
  /** The generated list call's query options to get each page with. */
  options: ListOptions<Item>;
  /**
   * The page a row's item opens, such as
   * `(book) => ({ to: "/books/$isbn", params: { isbn: book.isbn } })`. Each
   * row's first cell then links there, for the keyboard and middle-clicks, and
   * clicking anywhere on the row goes there too.
   */
  link?: (item: Item) => LinkOptions;
  /** Called with a row's item when the mouse moves onto the row. */
  onRowHover?: (item: Item) => void;
};

/**
 * A table with a column per chosen property of a schema, a page at a time. The
 * page is kept in the URL, as `?page=2`.
 */
export function SchemaTable<
  Schema extends ObjectSchema,
  Item extends Record<PropertyName<Schema>, unknown>,
>({
  schema,
  fields,
  options,
  link,
  onRowHover,
}: SchemaTableProps<Schema, Item>) {
  const { page = 1 } = useSearch({ strict: false });
  const navigate = useNavigate();
  const query = useQuery({
    ...options({ query: { offset: (page - 1) * PER_PAGE, limit: PER_PAGE } }),
    // Keep showing the last page while the next one loads.
    placeholderData: keepPreviousData,
  });

  // A page past the end, as after the last item on it is deleted or from an old
  // link, goes to the last page instead, in place of the URL.
  const lastPage =
    query.data && Math.max(1, Math.ceil(query.data.count / PER_PAGE));
  useEffect(() => {
    if (lastPage !== undefined && page > lastPage) {
      navigate({
        to: ".",
        search: (current) => ({ ...current, page: lastPage }),
        replace: true,
      });
    }
  }, [lastPage, page, navigate]);

  return (
    <QueryResult query={query}>
      {(data) => {
        if (data.count === 0) {
          return <Text color="fg.muted">No results</Text>;
        }
        return (
          <Stack gap={4} align="flex-start">
            <Table.Root interactive={link !== undefined}>
              <Table.Header>
                <Table.Row>
                  {fields.map((name) => (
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
                    cursor={link && "pointer"}
                    onClick={link && (() => navigate(link(item)))}
                    onMouseEnter={onRowHover && (() => onRowHover(item))}
                  >
                    {fields.map((name, column) => (
                      <Table.Cell key={name}>
                        {link && column === 0 ? (
                          <Link
                            {...link(item)}
                            // The link navigates itself, or opens a new tab.
                            onClick={(event) => event.stopPropagation()}
                          >
                            {formatValue(item[name])}
                          </Link>
                        ) : (
                          formatValue(item[name])
                        )}
                      </Table.Cell>
                    ))}
                  </Table.Row>
                ))}
              </Table.Body>
            </Table.Root>
            <Pagination.Root
              count={data.count}
              pageSize={PER_PAGE}
              page={page}
              onPageChange={(details) =>
                navigate({
                  to: ".",
                  search: (current) => ({ ...current, page: details.page }),
                })
              }
            >
              <ButtonGroup>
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
