/** @file Types for the object schemas generated in `src/client/schemas.gen.ts`. */

/** A property of a generated schema, such as `BookCreateSchema.properties.isbn`. */
export type PropertySchema = {
  readonly title?: string;
  readonly description?: string;
};

/** A generated object schema, such as `BookCreateSchema`. */
export type ObjectSchema = {
  readonly properties: Readonly<Record<string, PropertySchema>>;
  readonly required?: readonly string[];
};

/** The names of a schema's properties. */
export type PropertyName<Schema extends ObjectSchema> =
  keyof Schema["properties"] & string;
