EXECUTE AS USER = 'test'
DELETE
FROM [test].[apples]
WHERE [apid] = %(apid)s
REVERT
