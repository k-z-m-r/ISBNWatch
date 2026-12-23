# Testing

## Every package

- Keep each test simple: it checks one thing, and its name says what.
- Write the fewest tests that reach full coverage. One test covers the main path through the code, and each smaller branch, such as an error or an edge case, gets a test of its own.
- Cases that differ only in their inputs are one parametrized test, with `pytest.mark.parametrize` or `test.each`.
- Put a module's tests in their own file under the package's `tests/`, at the same path as the module, for example `backend/tests/api/routes/test_books.py` for `backend/app/api/routes/books.py`, or `frontend/tests/components/Fields/SchemaForm.test.tsx` for `frontend/src/components/Fields/SchemaForm.tsx`.

## Python packages

Test against the dev database and the live sites, not mocks.

Reach the database only through the `session` fixture in the package's `tests/conftest.py`. It refuses to run unless the stack is the dev stack, and rolls back everything a test changes. Fixtures never delete data a test didn't create. The `book` fixture gives a saved book.

Put values several tests use, such as `DUNE_ISBN13`, in the package's `tests/constants.py`.

## Frontend

Test against dummy schemas, service calls, and query and mutation options, not the generated ones, so backend changes don't break the tests.

Use the helpers in `frontend/tests/fixtures.tsx`: `renderWithProviders` to render a component, `renderAt` to render the app at a route, `mockService` to make a generated service call answer, and `apiError` for an error like the API's. Both render helpers include the toasts, cleared before each render, so find a toast by its text. `renderAt` gives the router its query client, so loaders run as in the app: mock the calls a route's loader makes for every test of its pages, as the book's tabs do with `readBook` in a `beforeEach`. Vitest unmounts what each test rendered and restores its mocks, so don't write `afterEach` hooks for either.
