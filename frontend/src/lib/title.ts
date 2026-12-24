/** @file Setting the browser tab's title. */

import { useEffect } from "react";

/**
 * Sets the tab's title to "<title> · ISBNWatch", or "ISBNWatch" without a
 * title, while the calling page is shown. When the page goes away, the title
 * goes back to "ISBNWatch", so a page without a title never keeps the last one.
 */
export function usePageTitle(title?: string) {
  useEffect(() => {
    document.title = title ? `${title} · ISBNWatch` : "ISBNWatch";
    return () => {
      document.title = "ISBNWatch";
    };
  }, [title]);
}
