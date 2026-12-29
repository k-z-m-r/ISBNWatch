/** @file An input built from a property of a generated schema. */

import {
  Field,
  HStack,
  IconButton,
  Input,
  Portal,
  Tooltip,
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

/** An input labelled by a property's title, with its description in a hint beside the label. */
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
          <Tooltip.Root openDelay={200}>
            <Tooltip.Trigger asChild>
              <IconButton
                aria-label={`About ${property.title}`}
                variant="ghost"
                size="2xs"
              >
                <LuInfo />
              </IconButton>
            </Tooltip.Trigger>
            <Portal>
              <Tooltip.Positioner>
                <Tooltip.Content>{property.description}</Tooltip.Content>
              </Tooltip.Positioner>
            </Portal>
          </Tooltip.Root>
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
