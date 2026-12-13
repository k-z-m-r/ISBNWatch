/** @file The book page: a book's cover and info, by its ISBN. */

import { DataList, Image, Spinner, Stack, Text } from "@chakra-ui/react";
import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { isAxiosError } from "axios";
import { BooksService } from "../../../client";
import { BookPublicSchema } from "../../../client/schemas.gen";
import { SchemaValue } from "../../../components/Fields/SchemaValue";

/** The route for `/books/$isbn`. */
export const Route = createFileRoute("/_layout/books/$isbn")({
  component: Books,
});

/** The book's cover, if it has one, above its title, author and ISBN. */
function Books() {
  const { isbn } = Route.useParams();
  const { data: book, error } = useQuery({
    queryKey: ["books", isbn],
    queryFn: async () => (await BooksService.readBook({ path: { isbn } })).data,
  });

  if (error !== null) {
    /** The API's reason, such as "Book not found", or the client's message. */
    const detail: unknown = isAxiosError(error)
      ? error.response?.data?.detail
      : undefined;
    return (
      <Text p={6} color="fg.error">
        {typeof detail === "string" ? detail : error.message}
      </Text>
    );
  }

  if (book === undefined) {
    return <Spinner m={6} />;
  }

  return (
    <Stack p={6} gap={6} align="flex-start">
      {book.imageUrl !== null && (
        <Image src={book.imageUrl} alt={`Cover of ${book.title}`} maxW="48" />
      )}
      <DataList.Root>
        <SchemaValue
          schema={BookPublicSchema}
          name="title"
          value={book.title}
        />
        <SchemaValue
          schema={BookPublicSchema}
          name="author"
          value={book.author}
        />
        <SchemaValue schema={BookPublicSchema} name="isbn" value={book.isbn} />
      </DataList.Root>
    </Stack>
  );
}
