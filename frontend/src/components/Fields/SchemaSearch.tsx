/** @file A search form built from a generated schema, kept in the URL. */

import { Button, Card, Collapsible, Stack, Text } from "@chakra-ui/react";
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
  fields: PropertyName<Schema>[];
};

/**
 * A field per chosen property of a schema and a Search button, like
 * `SchemaForm`, folded away under "Search Options" until opened. Searching puts the values in the URL, such as
 * `?title=dune`, leaving out empty ones, and goes back to the first page.
 */
export function SchemaSearch<Schema extends ObjectSchema>({
  schema,
  fields,
}: SchemaSearchProps<Schema>) {
  const search = validateSearchFields(useSearch({ strict: false }), fields);
  const [values, setValues] = useState<Record<string, string>>(() =>
    Object.fromEntries(fields.map((name) => [name, search[name] ?? ""])),
  );
  const navigate = useNavigate();

  return (
    <Collapsible.Root>
      <Collapsible.Trigger asChild>
        <Button variant="ghost" px={0}>
          Search Options
          <Collapsible.Indicator
            transition="transform 0.2s"
            _open={{ transform: "rotate(180deg)" }}
          >
            <LuChevronDown />
          </Collapsible.Indicator>
        </Button>
      </Collapsible.Trigger>
      <Collapsible.Content>
        <Card.Root variant="outline" maxW="md" mt={2}>
          <Card.Body>
            <form
              onSubmit={(event) => {
                event.preventDefault();
                navigate({
                  to: ".",
                  search: (current) => ({
                    ...current,
                    ...Object.fromEntries(
                      fields.map((name) => [name, values[name] || undefined]),
                    ),
                    page: undefined,
                  }),
                });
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
                {/* The API matches each value whole, with `*` as its wildcard. */}
                <Text color="fg.muted" textStyle="sm">
                  Use * as a wildcard.
                </Text>
                <Button type="submit" variant="solid">
                  Search
                </Button>
              </Stack>
            </form>
          </Card.Body>
        </Card.Root>
      </Collapsible.Content>
    </Collapsible.Root>
  );
}
