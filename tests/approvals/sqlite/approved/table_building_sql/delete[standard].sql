DELETE
FROM TEST
WHERE ((id = :id OR name = :id) AND parent = :parent);
