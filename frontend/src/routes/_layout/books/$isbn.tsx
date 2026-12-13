/** @file The book page: a book's cover and info, by its ISBN. */

import { Image, Stack } from "@chakra-ui/react";
import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { BooksService } from "../../../client";
import { BookPublicSchema } from "../../../client/schemas.gen";
import { QueryResult } from "../../../components/Common/QueryResult";
import { SchemaDataList } from "../../../components/Fields/SchemaDataList";

/** The route for `/books/$isbn`. */
export const Route = createFileRoute("/_layout/books/$isbn")({
  component: Books,
});

/** The book's cover, if it has one, above its title, author and ISBN. */
function Books() {
  const { isbn } = Route.useParams();
  const query = useQuery({
    queryKey: ["books", isbn],
    queryFn: async () => (await BooksService.readBook({ path: { isbn } })).data,
  });

  return (
    <QueryResult query={query}>
      {(book) => (
        <Stack gap={6} align="flex-start">
          {book.imageUrl !== null && (
            <Image
              src={book.imageUrl}
              alt={`Cover of ${book.title}`}
              maxW="48"
            />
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
