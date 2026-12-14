/** @file The book's Info tab: its cover and info, by its ISBN. */

import { Image, Skeleton, Stack } from "@chakra-ui/react";
import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { useState } from "react";
import { booksReadBookOptions } from "@/client/@tanstack/react-query.gen";
import { BookPublicSchema } from "@/client/schemas.gen";
import { QueryResult } from "@/components/Common/QueryResult";
import { SchemaDataList } from "@/components/Fields/SchemaDataList";

/** The route for `/books/$isbn`. */
export const Route = createFileRoute("/_layout/books/$isbn/")({
  component: BooksIsbnIndex,
});

/**
 * The book's cover, if it has one, above its title, author and ISBN. A
 * placeholder holds the cover's place until it loads.
 */
function BooksIsbnIndex() {
  const { isbn } = Route.useParams();
  const query = useQuery(booksReadBookOptions({ path: { isbn } }));
  // The URL of the cover that has loaded, so the next book's cover gets a
  // placeholder too.
  const [loadedCover, setLoadedCover] = useState<string | null>(null);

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
        </Stack>
      )}
    </QueryResult>
  );
}
