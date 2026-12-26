# Models

Name model fields in camelCase, for example `imageUrl` and `priceCents`.

Declare every field with `Field`, giving it a `title` and a `description`. These appear in the OpenAPI schema.

Type ISBNs a user sends with `ISBN`, which accepts an ISBN-10 or ISBN-13. Type stored and returned ISBNs with `ISBN13`. Both always hold the ISBN-13.

```python
title: str = Field(
    title="Title",
    description="The book's title.",
)
```

Table models and the base models they build on go in `shared/shared/models/`. Models only the API uses, such as `BookCreate` and `BookPublic`, go in `backend/app/models/`.

Every price has a `Condition`, New or Used. Interests have none: a book tracked at a store front is priced in every condition in that store front's `StoreFront.eligible_conditions`.

When you add a models module under `shared/shared/models/`, import its models in `shared/shared/models/__init__.py`. That is what registers their tables.
