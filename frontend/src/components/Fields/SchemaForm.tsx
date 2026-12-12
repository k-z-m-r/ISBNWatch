/** @file A form built from a generated request schema, sent to a generated service call. */

import { Button, Stack, Text } from "@chakra-ui/react";
import { isAxiosError } from "axios";
import { type FormEvent, useState } from "react";
import { SchemaField } from "./SchemaField";
import type { ObjectSchema } from "./schema";

/** A validation error, as FastAPI returns it in a 422's `detail`. */
type ValidationError = { loc: (string | number)[]; msg: string };

/** A generated service call that takes a request body, such as `BooksService.createBook`. */
// biome-ignore lint/suspicious/noExplicitAny: each service call types its own options.
type Action = (options: { body: any }) => Promise<{ data: unknown }>;

/** The props of `SchemaForm`. */
type SchemaFormProps<A extends Action> = {
  /** The generated request schema, such as `BookCreateSchema`. */
  schema: ObjectSchema;
  /** The generated service call to send the values to. */
  action: A;
  /**
   * Called with the response's data. The client throws on errors, so the call
   * always returns data.
   */
  onSuccess: (data: NonNullable<Awaited<ReturnType<A>>["data"]>) => void;
};

/** A form with a field per property of a request schema, sent to a service call. */
export function SchemaForm<A extends Action>({
  schema,
  action,
  onSuccess,
}: SchemaFormProps<A>) {
  /** The schema's property names, one field each. */
  const names = Object.keys(schema.properties);
  const [values, setValues] = useState<Record<string, string>>(() =>
    Object.fromEntries(names.map((name) => [name, ""])),
  );
  const [fieldErrors, setFieldErrors] = useState<Record<string, string>>({});
  const [formError, setFormError] = useState<string>();
  const [submitting, setSubmitting] = useState(false);

  /** Send the values, then show the API's errors or pass on its data. */
  async function handleSubmit(event: FormEvent) {
    event.preventDefault();
    setSubmitting(true);
    setFieldErrors({});
    setFormError(undefined);
    try {
      const { data } = await action({ body: values });
      onSuccess(data as NonNullable<Awaited<ReturnType<A>>["data"]>);
    } catch (error) {
      const detail: unknown = isAxiosError(error)
        ? error.response?.data?.detail
        : undefined;
      if (Array.isArray(detail)) {
        // A 422 names the field each error belongs to last in its `loc`.
        setFieldErrors(
          Object.fromEntries(
            (detail as ValidationError[]).map(({ loc, msg }) => [
              String(loc.at(-1)),
              msg,
            ]),
          ),
        );
      } else {
        setFormError(
          typeof detail === "string" ? detail : (error as Error).message,
        );
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit}>
      <Stack gap={4}>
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
        {formError !== undefined && <Text color="fg.error">{formError}</Text>}
        <Button type="submit" loading={submitting}>
          Submit
        </Button>
      </Stack>
    </form>
  );
}
