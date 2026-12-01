DELETE
FROM [test].[apples]
WHERE [pid] = %(pid)s
REVERT
