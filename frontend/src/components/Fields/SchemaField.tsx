/** @file An input built from a property of a generated schema. */

import {
  Field,
  HStack,
  IconButton,
  Input,
  Popover,
  Portal,
} from "@chakra-ui/react";
import { LuInfo } from "react-icons/lu";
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

/**
 * An input labelled by a property's title, with its description in a hint
 * beside the label, opened by clicking or tapping its icon, so it works on
 * touch screens too.
 */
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
        {property.description && (
          <Popover.Root>
            <Popover.Trigger asChild>
              <IconButton
                aria-label={`About ${property.title}`}
                variant="ghost"
                size="2xs"
              >
                <LuInfo />
              </IconButton>
            </Popover.Trigger>
            <Portal>
              <Popover.Positioner>
                <Popover.Content maxW="xs">
                  <Popover.Body textStyle="sm">
                    {property.description}
                  </Popover.Body>
                </Popover.Content>
              </Popover.Positioner>
            </Portal>
          </Popover.Root>
        )}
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
