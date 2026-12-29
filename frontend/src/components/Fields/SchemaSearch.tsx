/** @file A search form built from a generated schema, kept in the URL. */

import {
  Button,
  Card,
  Collapsible,
  HStack,
  Stack,
  Text,
} from "@chakra-ui/react";
import { useNavigate, useSearch } from "@tanstack/react-router";
import { useState } from "react";
import { LuChevronDown } from "react-icons/lu";
import { SchemaField } from "./SchemaField";
import type { ObjectSchema, PropertyName } from "./schema";

/**
 * Reads a search's values from the URL, such as `?title=dune`, for a route's
 * `validateSearch`. A value the router read as a number, such as an ISBN, comes
 * back as text, and one not in the URL as `undefined`.
 */
export function validateSearchFields<const Name extends string>(
  search: Record<string, unknown>,
  fields: readonly Name[],
): Partial<Record<Name, string>> {
  return Object.fromEntries(
    fields.map((name) => [
      name,
      search[name] == null ? undefined : String(search[name]),
    ]),
  ) as Partial<Record<Name, string>>;
}

/** The props of `SchemaSearch`. */
type SchemaSearchProps<Schema extends ObjectSchema> = {
  /** The generated item schema, such as `BookPublicSchema`. */
  schema: Schema;
  /** The properties to search, a field each, sent as the query parameters of their names. */
  fields: readonly PropertyName<Schema>[];
  /** How the list call matches the values, shown above the buttons, such as "Use * as a wildcard." */
  hint?: string;
};

/**
 * A field per chosen property of a schema, with Search and Clear buttons, like
 * `SchemaForm`, in a box folded away under "Search Options" unless the URL
 * holds a search. Searching puts the values in the URL, such as
 * `?title=dune`, leaving out empty ones, and goes back to the first page.
 */
export function SchemaSearch<Schema extends ObjectSchema>({
  schema,
  fields,
  hint,
}: SchemaSearchProps<Schema>) {
  const search = validateSearchFields(useSearch({ strict: false }), fields);

  return (
    // One bordered box: a header that opens it, then the search, so the search
    // stands apart from the page even while folded away.
    <Card.Root variant="outline" size="sm" maxW="sm" overflow="hidden">
      <Collapsible.Root
        defaultOpen={fields.some((name) => search[name] !== undefined)}
      >
        <Collapsible.Trigger asChild>
          <HStack
            as="button"
            w="full"
            justify="space-between"
            px={3}
            py={1.5}
            textStyle="sm"
            fontWeight="medium"
            cursor="pointer"
            _hover={{ bg: "bg.muted" }}
          >
            Search Options
            <Collapsible.Indicator
              transition="transform 0.2s"
              _open={{ transform: "rotate(180deg)" }}
            >
              <LuChevronDown />
            </Collapsible.Indicator>
          </HStack>
        </Collapsible.Trigger>
        <Collapsible.Content>
          <Card.Body borderTopWidth="1px">
            {/* Started again from the URL whenever it changes, as on Back. */}
            <SearchForm
              key={JSON.stringify(search)}
              schema={schema}
              fields={fields}
              hint={hint}
              search={search}
            />
          </Card.Body>
        </Collapsible.Content>
      </Collapsible.Root>
    </Card.Root>
  );
}

/**
 * The search's fields, starting from the URL's values, and its Search and Clear
 * buttons, which change the URL.
 */
function SearchForm<Schema extends ObjectSchema>({
  schema,
  fields,
  hint,
  search,
}: SchemaSearchProps<Schema> & {
  /** The URL's values, from `validateSearchFields`. */
  search: Partial<Record<string, string>>;
}) {
  const [values, setValues] = useState<Record<string, string>>(() =>
    Object.fromEntries(fields.map((name) => [name, search[name] ?? ""])),
  );
  const navigate = useNavigate();

  // Put the fields in the URL, without empty ones, from the first page.
  const setSearch = (next: Record<string, string>) =>
    navigate({
      to: ".",
      search: (current) => ({
        ...current,
        ...Object.fromEntries(
          fields.map((name) => [name, next[name].trim() || undefined]),
        ),
        page: undefined,
      }),
    });

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        setSearch(values);
      }}
    >
      <Stack gap={4}>
        {fields.map((name) => (
          <SchemaField<ObjectSchema>
            key={name}
            // Every field is optional, whatever the item schema requires.
            schema={{ properties: schema.properties }}
            name={name}
            value={values[name]}
            onChange={(value) =>
              setValues((current) => ({ ...current, [name]: value }))
            }
          />
        ))}
        {hint && (
          <Text color="fg.muted" textStyle="sm">
            {hint}
          </Text>
        )}
        <HStack>
          <Button type="submit" variant="solid">
            Search
          </Button>
          <Button
            variant="outline"
            onClick={() => {
              const empty = Object.fromEntries(
                fields.map((name) => [name, ""]),
              );
              setValues(empty);
              setSearch(empty);
            }}
          >
            Clear
          </Button>
        </HStack>
      </Stack>
    </form>
  );
}
