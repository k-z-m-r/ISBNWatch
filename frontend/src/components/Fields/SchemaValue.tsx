/** @file A read-only value labelled by a property of a generated schema. */

import { DataList } from "@chakra-ui/react";
import { formatValue } from "../../lib/format";
import type { ObjectSchema, PropertyName } from "./schema";

/** The props of `SchemaValue`. */
type SchemaValueProps<Schema extends ObjectSchema> = {
  /** The generated schema the property belongs to, such as `BookPublicSchema`. */
  schema: Schema;
  /** The property to label the value with. */
  name: PropertyName<Schema>;
  /** The value to show, as text from `formatValue`. */
  value: unknown;
};

/** A value labelled by a property of a generated schema, inside a `DataList.Root`. */
export function SchemaValue<Schema extends ObjectSchema>({
  schema,
  name,
  value,
}: SchemaValueProps<Schema>) {
  return (
    <DataList.Item>
      <DataList.ItemLabel>{schema.properties[name].title}</DataList.ItemLabel>
      <DataList.ItemValue>{formatValue(value)}</DataList.ItemValue>
    </DataList.Item>
  );
}
