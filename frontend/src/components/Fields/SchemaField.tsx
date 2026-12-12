/** @file An input built from a property of a generated schema. */

import { Field, HStack, Input, Popover, Portal, Text } from "@chakra-ui/react";
import type { ObjectSchema, PropertyName } from "./schema";

/** The props of `SchemaField`. */
type SchemaFieldProps<Schema extends ObjectSchema> = {
  /** The generated schema the property belongs to, such as `BookCreateSchema`. */
  schema: Schema;
  /** The property to render an input for. */
  name: PropertyName<Schema>;
  /** The input's current value. */
  value: string;
  /** Called with the input's new value on every change. */
  onChange: (value: string) => void;
  /** An error to show under the input, if any. */
  error?: string;
};

/** An input labelled and described by a property of a generated schema. */
export function SchemaField<Schema extends ObjectSchema>({
  schema,
  name,
  value,
  onChange,
  error,
}: SchemaFieldProps<Schema>) {
  /** The property's title and description, from the schema. */
  const property = schema.properties[name];
  return (
    <Field.Root
      required={schema.required?.includes(name)}
      invalid={error !== undefined}
    >
      <HStack gap={1}>
        <Field.Label>
          {property.title}
          <Field.RequiredIndicator />
        </Field.Label>
        <Popover.Root>
          <Popover.Trigger asChild>
            <Text as="span" color="fg.muted" cursor="pointer">
              (?)
            </Text>
          </Popover.Trigger>
          <Portal>
            <Popover.Positioner>
              <Popover.Content>
                <Popover.Body>{property.description}</Popover.Body>
              </Popover.Content>
            </Popover.Positioner>
          </Portal>
        </Popover.Root>
      </HStack>
      <Input
        name={name}
        value={value}
        onChange={(event) => onChange(event.target.value)}
      />
      <Field.ErrorText>{error}</Field.ErrorText>
    </Field.Root>
  );
}
