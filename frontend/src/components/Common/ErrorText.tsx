/** @file An error, shown as text in the error color. */

import { Text } from "@chakra-ui/react";
import { errorMessage } from "../../lib/errors";

/** The props of `ErrorText`. */
type ErrorTextProps = {
  /** The error to show, such as one an API call threw. */
  error: unknown;
};

/** The API's reason for an error, or the error's own message, in the error color. */
export function ErrorText({ error }: ErrorTextProps) {
  return <Text color="fg.error">{errorMessage(error)}</Text>;
}
