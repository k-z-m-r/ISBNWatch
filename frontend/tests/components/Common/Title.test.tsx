/** @file Tests for `Title`. */

import { waitFor } from "@testing-library/react";
import { expect, test } from "vitest";
import { Title } from "@/components/Common/Title";
import { renderWithProviders } from "../../fixtures";

test("titles the tab with the page's name, then the app's", async () => {
  renderWithProviders(<Title title="Books" />);

  await waitFor(() => expect(document.title).toBe("Books · ISBNWatch"));
});

test("titles the tab with the app's name without a title", async () => {
  renderWithProviders(<Title />);

  await waitFor(() => expect(document.title).toBe("ISBNWatch"));
});
