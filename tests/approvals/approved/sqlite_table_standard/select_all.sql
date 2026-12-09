SELECT
    id,
    name,
    count,
    parent,
    fixed
FROM TEST
WHERE (parent = :parent AND count > 7)
