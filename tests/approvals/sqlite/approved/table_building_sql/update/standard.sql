UPDATE TEST
SET
    name = :name,
    count = :count,
    fixed = :fixed
WHERE ((id = :id OR name = :id) AND parent = :parent AND count > 7)
