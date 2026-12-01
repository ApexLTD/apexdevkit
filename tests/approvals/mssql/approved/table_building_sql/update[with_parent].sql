UPDATE [test].[apples]
SET
    clr = %(clr)s
WHERE ([apid] = %(apid)s AND [pid] = %(pid)s)
REVERT
