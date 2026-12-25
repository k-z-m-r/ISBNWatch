/** @file A button that switches the app between light and dark mode. */

import { IconButton } from "@chakra-ui/react";
import { useTheme } from "next-themes";
import { FiMoon, FiSun } from "react-icons/fi";

/**
 * A moon in light mode and a sun in dark mode, switching to the other. The
 * theme provider in `main.tsx` saves the choice, so pages and tabs keep it.
 */
export function ThemeToggle() {
  const { resolvedTheme, setTheme } = useTheme();
  const dark = resolvedTheme === "dark";

  return (
    <IconButton
      aria-label={dark ? "Switch to light mode" : "Switch to dark mode"}
      onClick={() => setTheme(dark ? "light" : "dark")}
    >
      {dark ? <FiSun /> : <FiMoon />}
    </IconButton>
  );
}
