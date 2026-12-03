SELECT count(*) AS n_items
FROM TEST
WHERE (parent = :parent AND count > 7)
