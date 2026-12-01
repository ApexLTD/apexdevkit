UPDATE [test].[apples]
SET
    uuid = %(uuid)s,
    clr = %(clr)s
WHERE ([apid] = %(apid)s OR [uuid] = %(apid)s)
REVERT
