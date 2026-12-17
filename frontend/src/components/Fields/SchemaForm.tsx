/** @file A form built from a generated request schema, sent with generated mutation options. */

import { Button, Stack } from "@chakra-ui/react";
import { type UseMutationOptions, useMutation } from "@tanstack/react-query";
import { useState } from "react";
import { validationErrors } from "@/lib/errors";
import { SchemaField } from "./SchemaField";
import type { ObjectSchema } from "./schema";

/** The props of `SchemaForm`. */
type SchemaFormProps<Data> = {
  /** The generated request schema, such as `BookCreateSchema`. */
  schema: ObjectSchema;
  /** The generated mutation options to send the values with, such as `booksCreateBookMutation()`. */
  // biome-ignore lint/suspicious/noExplicitAny: each call types its own body and error.
  mutation: UseMutationOptions<Data, any, { body: any }>;
  /** Called with the response's data. */
  onSuccess: (data: Data) => void;
};

/**
 * A form with a field per property of a request schema, sent as the body of a
 * mutation. A 422's errors show under their fields; the query client toasts
 * any other failure, and never a 422.
 */
export function SchemaForm<Data>({
  schema,
  mutation,
  onSuccess,
}: SchemaFormProps<Data>) {
  /** The schema's property names, one field each. */
  const names = Object.keys(schema.properties);
  const [values, setValues] = useState<Record<string, string>>(() =>
    Object.fromEntries(names.map((name) => [name, ""])),
  );
  const { mutate, error, isPending } = useMutation({
    ...mutation,
    onSuccess: (data) => onSuccess(data),
  });
  // A 422 names the field each error belongs to last in its `loc`.
  const fieldErrors: Record<string, string> = Object.fromEntries(
    (validationErrors(error) ?? []).map(({ loc, msg }) => [
      String(loc.at(-1)),
      msg,
    ]),
  );

  return (
    <form
      onSubmit={(event) => {
        event.preventDefault();
        mutate({ body: values });
      }}
    >
      <Stack gap={4} maxW="md">
        {names.map((name) => (
          <SchemaField
            key={name}
            schema={schema}
            name={name}
            value={values[name]}
            onChange={(value) =>
              setValues((current) => ({ ...current, [name]: value }))
            }
            error={fieldErrors[name]}
          />
        ))}
        <Button type="submit" variant="solid" loading={isPending}>
          Submit
        </Button>
      </Stack>
    </form>
  );
}
