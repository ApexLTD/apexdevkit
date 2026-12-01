DELETE
FROM [test].[apples]
WHERE ([apid] = %(apid)s AND [pid] = %(pid)s)
REVERT
