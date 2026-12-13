/** @file A list of an item's values, labelled by the properties of a generated schema. */

import { DataList } from "@chakra-ui/react";
import type { ObjectSchema, PropertyName } from "./schema";
import { SchemaValue } from "./SchemaValue";

/** The props of `SchemaDataList`. */
type SchemaDataListProps<Schema extends ObjectSchema> = {
  /** The generated item schema, such as `BookPublicSchema`. */
  schema: Schema;
  /** The properties to show, one row each, in order. */
  fields: PropertyName<Schema>[];
  /** The item to show the values of, such as a book. */
  item: Record<PropertyName<Schema>, unknown>;
};

/** A row per chosen property of a schema, its title beside the item's value. */
export function SchemaDataList<Schema extends ObjectSchema>({
  schema,
  fields,
  item,
}: SchemaDataListProps<Schema>) {
  return (
    <DataList.Root>
      {fields.map((name) => (
        <SchemaValue
          key={name}
          schema={schema}
          name={name}
          value={item[name]}
        />
      ))}
    </DataList.Root>
  );
}
