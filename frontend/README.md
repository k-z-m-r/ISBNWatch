# Frontend

`frontend/` holds the app's web interface.

## Checks and tests

With the dev stack up, run its tests with `make frontend-test` in the frontend container. They follow [`docs/testing.md`](../docs/testing.md).

## API client

The API client in `frontend/src/client/` is generated from the backend's OpenAPI schema. After changing the backend's models or routes, run `make frontend-generate_client` in the frontend dev container, with the dev stack up, and commit the result. Never edit `frontend/src/client/` by hand.

Call the API only through the generated code: get data with the generated query options, such as `booksReadBookOptions`, send changes with the generated mutation options, such as `booksDeleteBookMutation()`, and refresh cached data with the generated query keys, such as `booksReadBooksQueryKey()`. Never write a query key by hand. A change that takes several calls, such as saving a book's tracking, is one `useMutation` whose `mutationFn` awaits the generated services in turn.

Queries reuse data loaded in the last 30 seconds instead of loading it again, so a change must refresh what it changes with `invalidateQueries`. A change that deletes an item also removes its query with `removeQueries`, once its page is gone, so the item's address shows the not-found page: see the book's Delete button.

## Fields and forms

Build inputs and read-only values from the generated schemas, such as `BookCreateSchema`, instead of writing them by hand. The components in `frontend/src/components/Fields/` take each field's label and description from the schema:

- `SchemaForm` renders a field per property of a request schema and sends the values with generated mutation options, such as `booksCreateBookMutation()`. A 422's errors show under their fields.
- `SchemaField` renders one property as an input, with its description in a hint beside its label, opened by clicking or tapping its icon.
- `SchemaValue` renders one property's value with its label.
- `SchemaDataList` renders an item's values as a `SchemaValue` per chosen property of an item schema.
- `SchemaSearch` renders a `SchemaField` per chosen property of an item schema, none required, in a box folded under "Search Options" unless the URL holds a search, with an optional `hint` on how the list call matches, such as "Use * as a wildcard." Its Search button puts the values in the URL under their names, such as `?title=dune`, and its Clear button takes them out, both going back to the first page. Keep the properties in one constant in the route file, read them in its `validateSearch` with `validateSearchFields(search, fields)`, beside `validateTableSearch`, and pass them to `SchemaTable` as its `filters`, which it sends with each page: see the books page's `SEARCH_FIELDS`.
- `SchemaTable` renders a paginated table of a list call's results, with a column per chosen property of an item schema. It takes the list call's generated query options and keeps its page, rows per page (`limit`) and sort in the URL, so give its route `validateSearch: validateTableSearch`. Without them in the URL, it uses its `defaultLimit` and `defaultSort`. Clicking a header sorts by that column too, through TanStack Table.

Use `SchemaTable` to show a list, `SchemaSearch` to search it, `SchemaDataList` to show one item and `SchemaForm` to create one.

## Feedback

The query client from `createQueryClient()` in `frontend/src/lib/queryClient.ts` reports every change, so components don't call `toaster` for it:

- A failed change is toasted with the API's reason. A failed load isn't: `QueryResult` shows it where the content would be. Loads retry only failures that may pass next time, never a 4xx.
- A 422 is never toasted: its errors belong under a form's fields.
- A change that succeeds toasts its `meta.success`, such as `useMutation({ ...booksDeleteBookMutation(), meta: { success: "Book deleted" } })`. Leave it out for a change that needs no message.

The router handles the rest. An error while rendering shows the root route's error page, and an address with no page, or an item the API doesn't have (see Routes), shows its not-found page. A page whose loader takes longer than a second shows a spinner, and hovering a link starts loading its page.

## Styling

Set colors, sizes and variants once, in the theme in `frontend/src/theme.ts`, not with style props. Use style props only for what the theme can't know, such as a component's layout (`gap`, `maxW`) or a state of it (`_currentPage`). Colors that identify data, such as each store's line on a chart, are the exception: define them in the file that draws them. So is `colorPalette="red"` on buttons that destroy data, such as Delete.

## Functions and components

Make a function or component only when it's used in more than one place, when it's a route's component, or when it's a self-contained part of a route with its own state, such as `PriceChart` in `frontend/src/components/Prices/`. Otherwise, write the code where it's used.

## Routes

Lay out each route file in `frontend/src/routes/` the same way, in this order:

1. A `/** @file ... */` comment.
2. The imports.
3. Any constants the route uses, such as the books page's `SEARCH_FIELDS`.
4. The route, `export const Route = createFileRoute(...)({ component: ... })`, under ``/** The route for `<path>`. */``. A route that only redirects, such as `_layout/index.tsx`, has no component and ends here.
5. The route's component, a documented function declaration named in PascalCase after the file's path, leaving out the `_layout/` folder and writing a `$parameter` folder as its name: `Root` for `__root.tsx`, `Layout` for `_layout.tsx`, `BooksRoute` for `_layout/books/route.tsx`, `BooksIndex` for `_layout/books/index.tsx`, `BooksNew` for `_layout/books/new.tsx`, `BooksIsbnRoute` for `_layout/books/$isbn/route.tsx`, `BooksIsbnIndex` for `_layout/books/$isbn/index.tsx`, `BooksIsbnPrices` for `_layout/books/$isbn/prices.tsx` and `BooksIsbnTracking` for `_layout/books/$isbn/tracking.tsx`. Export it only when another route renders it.

Give a layout route's pages tabs with `RouteTabs`, from `frontend/src/components/Common/`, linking each tab to its page's path.

The root route, in `__root.tsx`, renders the toasts below every page, and its `errorComponent` and `notFoundComponent` are the app's error and not-found pages. It gives every route's `loader` the query client, as `context.queryClient`.

A route whose address names an item, such as `/books/$isbn`, loads the item in its `loader` with `queryClient.query({ ...options, staleTime: "static" })`, and throws `notFound()` when the API answers 404 (no such item) or 422 (not a valid name for one). Other failures are left to the page, which shows them as failed loads. Its pages use the same query options, so they reuse what the loader loaded.

## Imports

Import from `frontend/src/` with the `@/` alias, such as `@/client/types.gen` or `@/components/Common/QueryResult`, instead of climbing folders with `../`. Relative imports that don't climb, such as `./schema` or `./client/client.gen`, stay relative. Tests import `tests/fixtures.tsx` by its relative path.

## Doc comments

Start each file with a `/** @file ... */` comment saying what it holds. Put a `/** ... */` comment above each function, type, top-level variable and prop.
