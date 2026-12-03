SELECT
    id, name, count, parent, fixed
FROM Test
WHERE parent = :parent
