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
      // next-themes renders a script that sets the theme before a server-rendered
      // page paints. This app renders in the browser, where React never runs it
      // and warns about it, but not about a script that isn't JavaScript.
      scriptProps={{ type: "application/json" }}
    >
      {children}
    </NextThemeProvider>
  );
}
