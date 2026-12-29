/** @file A paginated, sortable table built from a generated schema, filled by a generated list call. */

import {
  Button,
  ButtonGroup,
  Icon,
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
import {
  type ColumnDef,
  type ColumnSort,
  functionalUpdate,
  rowSortingFeature,
  tableFeatures,
  useTable,
} from "@tanstack/react-table";
import { useEffect, useMemo } from "react";
import { FiChevronLeft, FiChevronRight } from "react-icons/fi";
import { LuChevronDown, LuChevronsUpDown, LuChevronUp } from "react-icons/lu";
import { Link } from "@/components/Common/Link";
import { QueryResult } from "@/components/Common/QueryResult";
import { formatValue } from "@/lib/format";
import type { ObjectSchema, PropertyName } from "./schema";

/**
 * Reads the table's page, rows per page and sort from the URL, as
 * `?page=2&limit=50&sort=-title,author`, for a route's `validateSearch`.
 * Without them, the table starts on page 1, with its `defaultLimit` and
 * `defaultSort`. An empty `?sort=` is no sort at all.
 */
export function validateTableSearch(search: Record<string, unknown>): {
  page?: number;
  limit?: number;
  sort?: string;
} {
  return {
    page: Number(search.page) || undefined,
    limit: Number(search.limit) || undefined,
    sort: typeof search.sort === "string" ? search.sort : undefined,
  };
}

/** The table's features: sorting, which the API does. */
const features = tableFeatures({ rowSortingFeature });

/** No rows while the first page loads: one array, so rows aren't redone. */
const noItems: never[] = [];

/**
 * Each sort direction's chevron, faint for an unsorted column, and how
 * `aria-sort` says it.
 */
const SORT_ICONS = {
  asc: <LuChevronUp />,
  desc: <LuChevronDown />,
  none: <Icon as={LuChevronsUpDown} color="fg.subtle" />,
};
const ARIA_SORT = {
  asc: "ascending",
  desc: "descending",
  none: "none",
} as const;

/** A page of a list call's results, such as `Paginated[BookPublic]`. */
type Page<Item> = { count: number; items: Item[] };

/** A generated list call's query options, such as `booksReadBooksOptions`. */
type ListOptions<Item, Filters> = (options: {
  query: Filters & { offset: number; limit: number; sort: string[] };
}) => {
  queryKey: QueryKey;
  // biome-ignore lint/suspicious/noExplicitAny: each list call types its own key.
  queryFn?: QueryFunction<Page<Item>, any> | SkipToken;
};

/** The props of `SchemaTable`. */
export type SchemaTableProps<
  Schema extends ObjectSchema,
  // Each row is keyed by its item's `id`.
  Item extends Record<PropertyName<Schema>, unknown> & { id: string },
  Filters extends object,
> = {
  /** The generated item schema, such as `BookPublicSchema`. */
  schema: Schema;
  /** The properties to show, one column each, in order. */
  fields: PropertyName<Schema>[];
  /** The generated list call's query options to get each page with. */
  options: ListOptions<Item, Filters>;
  /** The list call's other query parameters, sent with each page, such as a `SchemaSearch`'s `{ title: "dune" }`. */
  filters?: Filters;
  /** The rows on each page while the URL doesn't say, such as 20. */
  defaultLimit: number;
  /**
   * The columns to sort by while the URL has none, each with `-` in front to
   * sort it descending, such as `["title"]`.
   */
  defaultSort: string[];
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
 * A table with a column per chosen property of a schema, a page at a time.
 * Clicking a column's header adds it to the sort, then flips it, then takes it
 * out. The page, its size and the sort are kept in the URL, as
 * `?page=2&limit=50&sort=-title,author`.
 */
export function SchemaTable<
  Schema extends ObjectSchema,
  Item extends Record<PropertyName<Schema>, unknown> & { id: string },
  Filters extends object = object,
>({
  schema,
  fields,
  options,
  filters,
  defaultLimit,
  defaultSort,
  link,
  onRowHover,
}: SchemaTableProps<Schema, Item, Filters>) {
  // The page, its size and the sort from the URL, such as
  // `?page=2&limit=50&sort=-title,author`.
  const search = useSearch({ strict: false });
  const page = search.page ?? 1;
  const limit = search.limit ?? defaultLimit;
  const sort = search.sort?.split(",").filter(Boolean) ?? defaultSort;

  // Change some of the URL's search, keeping the rest, such as a route's own.
  const navigate = useNavigate();
  const setSearch = (
    changes: { page?: number; limit?: number; sort?: string },
    replace = false,
  ) =>
    navigate({
      to: ".",
      search: (current) => ({ ...current, ...changes }),
      replace,
    });

  const query = useQuery({
    ...options({
      query: {
        // Without filters, TypeScript can't prove `{}` is a `Filters`, though a
        // list call's query parameters are always optional.
        ...(filters as Filters),
        offset: (page - 1) * limit,
        limit,
        sort,
      },
    }),
    // Keep showing the last page while the next one loads.
    placeholderData: keepPreviousData,
  });

  // A column per property. The first cell links to the row's page, for the
  // keyboard and middle-clicks; the link navigates itself, or opens a new tab.
  const columns = useMemo(
    () =>
      fields.map(
        (name, index): ColumnDef<typeof features, Item> => ({
          accessorKey: name,
          header: schema.properties[name].title ?? name,
          cell: (context) => {
            const value = formatValue(context.getValue());
            return link && index === 0 ? (
              <Link
                {...link(context.row.original)}
                onClick={(event) => event.stopPropagation()}
              >
                {value}
              </Link>
            ) : (
              value
            );
          },
        }),
      ),
    [fields, schema, link],
  );

  // The API sorts each page, so the table only keeps track of the sort, as
  // TanStack Table's `{ id: "title", desc: true }` for `-title`.
  const sorting = sort.map(
    (column): ColumnSort => ({
      id: column.replace(/^-/, ""),
      desc: column.startsWith("-"),
    }),
  );
  const table = useTable({
    features,
    columns,
    data: query.data?.items ?? noItems,
    getRowId: (item) => item.id,
    state: { sorting },
    onSortingChange: (updater) => {
      const next = functionalUpdate(updater, sorting)
        .map(({ id, desc }) => (desc ? `-${id}` : id))
        .join(",");
      // A new sort starts again from the first page. Taking out every column
      // leaves `?sort=` empty, so the table is unsorted, not in `defaultSort`.
      setSearch({ page: undefined, sort: next });
    },
    manualSorting: true,
    enableMultiSort: true,
    isMultiSortEvent: () => true,
  });

  // Fix the URL in place: one at a time, each render.
  const lastPage =
    query.data && Math.max(1, Math.ceil(query.data.count / limit));
  useEffect(() => {
    if (search.limit === undefined) {
      // It always shows the page size, as `defaultLimit` if nothing else.
      setSearch({ limit: defaultLimit }, true);
    } else if (lastPage !== undefined && page > lastPage) {
      // A page past the end, as after the last item on it is deleted or from
      // an old link, goes to the last page instead.
      setSearch({ page: lastPage }, true);
    }
  });

  return (
    <QueryResult query={query}>
      {(data) => {
        if (data.count === 0) {
          return <Text color="fg.muted">No results</Text>;
        }
        return (
          <Stack gap={4} align="flex-start">
            {/*
             * Even column widths, which don't shift with each page's text. Text
             * too long for its cell is cut off with "…", in full on hover.
             */}
            <Table.Root interactive={link !== undefined} tableLayout="fixed">
              <Table.Header>
                <Table.Row>
                  {table.getFlatHeaders().map((header) => {
                    const direction = header.column.getIsSorted() || "none";
                    return (
                      <Table.ColumnHeader
                        key={header.id}
                        aria-sort={ARIA_SORT[direction]}
                      >
                        <Button
                          px={0}
                          gap={1}
                          _icon={{ boxSize: 3 }}
                          onClick={header.column.getToggleSortingHandler()}
                        >
                          <table.FlexRender header={header} />
                          {SORT_ICONS[direction]}
                        </Button>
                      </Table.ColumnHeader>
                    );
                  })}
                </Table.Row>
              </Table.Header>
              <Table.Body>
                {table.getRowModel().rows.map((row) => (
                  <Table.Row
                    key={row.id}
                    cursor={link && "pointer"}
                    onClick={link && (() => navigate(link(row.original)))}
                    onMouseEnter={
                      onRowHover && (() => onRowHover(row.original))
                    }
                  >
                    {row.getAllCells().map((cell) => (
                      <Table.Cell
                        key={cell.id}
                        truncate
                        title={formatValue(cell.getValue())}
                      >
                        <table.FlexRender cell={cell} />
                      </Table.Cell>
                    ))}
                  </Table.Row>
                ))}
              </Table.Body>
            </Table.Root>
            <Pagination.Root
              count={data.count}
              pageSize={limit}
              page={page}
              onPageChange={(details) => setSearch({ page: details.page })}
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
