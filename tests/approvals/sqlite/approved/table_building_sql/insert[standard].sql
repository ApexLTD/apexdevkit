INSERT
INTO TEST
(
    id,
    name,
    count,
    parent,
    fixed
)
VALUES (
    :id,
    :name,
    :count,
    :parent,
    :fixed
)
RETURNING
    id,
    name,
    count,
    parent,
    fixed
