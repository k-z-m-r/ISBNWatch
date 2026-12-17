/** @file Short messages that pop up in the corner, such as "Book deleted". */

import {
  Toaster as ChakraToaster,
  createToaster,
  Portal,
  Stack,
  Toast,
} from "@chakra-ui/react";

/** The app's toasts: show one with `toaster.create({ type, title })`. */
export const toaster = createToaster({ placement: "bottom-end" });

/** Draws the toasts from `toaster`, each with its icon, title and description. */
export function Toaster() {
  return (
    <Portal>
      {/* Inset from both edges on narrow screens. */}
      <ChakraToaster toaster={toaster} insetInline={{ mdDown: "4" }}>
        {(toast) => (
          // A fixed width: without one, a toast shrinks until its text is hidden.
          <Toast.Root width={{ md: "sm" }}>
            <Toast.Indicator />
            <Stack gap="1" flex="1" maxWidth="100%">
              {toast.title && <Toast.Title>{toast.title}</Toast.Title>}
              {toast.description && (
                <Toast.Description>{toast.description}</Toast.Description>
              )}
            </Stack>
            <Toast.CloseTrigger />
          </Toast.Root>
        )}
      </ChakraToaster>
    </Portal>
  );
}
