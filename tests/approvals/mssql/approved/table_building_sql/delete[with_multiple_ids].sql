DELETE
FROM [test].[apples]
WHERE ([apid] = %(apid)s OR [uuid] = %(apid)s)
REVERT
