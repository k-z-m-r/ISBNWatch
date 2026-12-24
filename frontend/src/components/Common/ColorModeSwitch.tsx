/** @file A button that switches the app between light and dark mode. */

import { IconButton } from "@chakra-ui/react";
import { useState } from "react";
import { FiMoon, FiSun } from "react-icons/fi";

/**
 * A moon in light mode and a sun in dark mode, switching to the other. The mode
 * is Chakra's `dark` class on `<html>`, outside any route, so it stays while
 * moving between pages. Nothing is saved, so every load starts light.
 */
export function ColorModeSwitch() {
  // Read from `<html>`, so it's right again when the header comes back after a
  // page without it, such as the not-found page.
  const [dark, setDark] = useState(() =>
    document.documentElement.classList.contains("dark"),
  );

  return (
    <IconButton
      aria-label={dark ? "Switch to light mode" : "Switch to dark mode"}
      onClick={() => {
        const html = document.documentElement;
        html.classList.toggle("dark", !dark);
        // The browser's own controls, such as date inputs and scrollbars.
        html.style.colorScheme = dark ? "light" : "dark";
        setDark(!dark);
      }}
    >
      {dark ? <FiSun /> : <FiMoon />}
    </IconButton>
  );
}
