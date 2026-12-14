/** @file The app's Chakra theme: Chakra's defaults, in teal, with small ghost buttons and small inputs. */

import { createSystem, defaultConfig, defineConfig } from "@chakra-ui/react";

/** The app's Chakra system, for `ChakraProvider`. */
export const system = createSystem(
  defaultConfig,
  defineConfig({
    globalCss: { html: { colorPalette: "teal" } },
    theme: {
      recipes: {
        button: { defaultVariants: { variant: "ghost", size: "sm" } },
        input: { defaultVariants: { size: "sm" } },
      },
    },
  }),
);
