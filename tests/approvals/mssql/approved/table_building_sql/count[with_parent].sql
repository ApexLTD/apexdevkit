SELECT count(*) AS n_items
FROM [test].[apples]
WHERE [pid] = %(pid)s
REVERT
