/** @file The book's Info tab: its cover and info, by its ISBN, and a button to delete it. */

import {
  Button,
  Dialog,
  Image,
  Portal,
  Skeleton,
  Stack,
} from "@chakra-ui/react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute, useNavigate } from "@tanstack/react-router";
import { useState } from "react";
import {
  booksDeleteBookMutation,
  booksReadBookOptions,
  booksReadBooksQueryKey,
} from "@/client/@tanstack/react-query.gen";
import { BookPublicSchema } from "@/client/schemas.gen";
import { ErrorText } from "@/components/Common/ErrorText";
import { QueryResult } from "@/components/Common/QueryResult";
import { SchemaDataList } from "@/components/Fields/SchemaDataList";

/** The route for `/books/$isbn`. */
export const Route = createFileRoute("/_layout/books/$isbn/")({
  component: BooksIsbnIndex,
});

/**
 * The book's cover, if it has one, above its title, author and ISBN. A
 * placeholder holds the cover's place until it loads. Under them, a button
 * deletes the book once you confirm, then goes to the books.
 */
function BooksIsbnIndex() {
  const { isbn } = Route.useParams();
  const query = useQuery(booksReadBookOptions({ path: { isbn } }));
  // The URL of the cover that has loaded, so the next book's cover gets a
  // placeholder too.
  const [loadedCover, setLoadedCover] = useState<string | null>(null);
  const queryClient = useQueryClient();
  const navigate = useNavigate();
  const deletion = useMutation({
    ...booksDeleteBookMutation(),
    onSuccess: () => {
      // Refetch the books, so the table drops this one.
      queryClient.invalidateQueries({ queryKey: booksReadBooksQueryKey() });
      navigate({ to: "/books" });
    },
  });

  return (
    <QueryResult query={query}>
      {(book) => (
        <Stack gap={6} align="flex-start">
          {book.imageUrl !== null && (
            <Skeleton
              loading={loadedCover !== book.imageUrl}
              aria-busy={loadedCover !== book.imageUrl}
              w="48"
              aspectRatio={2 / 3}
            >
              <Image
                src={book.imageUrl}
                alt={`Cover of ${book.title}`}
                w="full"
                h="full"
                fit="contain"
                onLoad={() => setLoadedCover(book.imageUrl)}
                // Stop the placeholder for a cover that can't load, too.
                onError={() => setLoadedCover(book.imageUrl)}
              />
            </Skeleton>
          )}
          <SchemaDataList
            schema={BookPublicSchema}
            fields={["title", "author", "isbn"]}
            item={book}
          />
          <Dialog.Root role="alertdialog">
            <Dialog.Trigger asChild>
              <Button variant="solid" colorPalette="red">
                Delete
              </Button>
            </Dialog.Trigger>
            <Portal>
              <Dialog.Backdrop />
              <Dialog.Positioner>
                <Dialog.Content>
                  <Dialog.Header>
                    <Dialog.Title>Delete book</Dialog.Title>
                  </Dialog.Header>
                  <Dialog.Body>
                    <Stack gap={4}>
                      <Dialog.Description>
                        {book.title}, its tracked stores and its price history
                        will be permanently deleted. Are you sure?
                      </Dialog.Description>
                      {deletion.error !== null && (
                        <ErrorText error={deletion.error} />
                      )}
                    </Stack>
                  </Dialog.Body>
                  <Dialog.Footer>
                    <Dialog.ActionTrigger asChild>
                      <Button variant="outline" disabled={deletion.isPending}>
                        Cancel
                      </Button>
                    </Dialog.ActionTrigger>
                    <Button
                      variant="solid"
                      colorPalette="red"
                      loading={deletion.isPending}
                      onClick={() => deletion.mutate({ path: { isbn } })}
                    >
                      Delete
                    </Button>
                  </Dialog.Footer>
                </Dialog.Content>
              </Dialog.Positioner>
            </Portal>
          </Dialog.Root>
        </Stack>
      )}
    </QueryResult>
  );
}
