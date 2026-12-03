SELECT
    [apid],
    [clr],
    [pid]
FROM [test].[apples]
WHERE ([apid] = %(apid)s AND [pid] = %(pid)s)
REVERT
