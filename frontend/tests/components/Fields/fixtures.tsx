/** @file A dummy schema and a render helper shared by the schema field tests. */

import { ChakraProvider, defaultSystem } from "@chakra-ui/react";
import { render } from "@testing-library/react";
import type { ReactNode } from "react";

/** A dummy schema, shaped like the generated ones. */
export const ThingSchema = {
  properties: {
    name: { type: "string", title: "Name", description: "The thing's name." },
    note: { type: "string", title: "Note", description: "A note about it." },
  },
  type: "object",
  required: ["name"],
} as const;

/** Render a component inside the app's Chakra provider. */
export function renderWithChakra(ui: ReactNode) {
  return render(<ChakraProvider value={defaultSystem}>{ui}</ChakraProvider>);
}
