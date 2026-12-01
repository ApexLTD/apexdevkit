SELECT
    [apid],
    [uuid],
    [clr]
FROM [test].[apples]
WHERE ([apid] = %(apid)s OR [uuid] = %(apid)s)
REVERT
