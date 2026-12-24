/** @file The app's light or dark theme, saved in the browser. */

import { ThemeProvider as NextThemeProvider } from "next-themes";
import type { ReactNode } from "react";

/**
 * The theme, as Chakra's class on `<html>`, saved in the browser under `theme`
 * so reloads and new tabs keep it. It starts light, without following the
 * operating system.
 */
export function ThemeProvider({ children }: { children: ReactNode }) {
  return (
    <NextThemeProvider
      attribute="class"
      defaultTheme="light"
      enableSystem={false}
      disableTransitionOnChange
    >
      {children}
    </NextThemeProvider>
  );
}
