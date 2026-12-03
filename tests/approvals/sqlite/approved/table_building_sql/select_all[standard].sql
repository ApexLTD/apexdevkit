SELECT
    id,
    name,
    count,
    parent,
    fixed
FROM TEST
WHERE parent = :parent
