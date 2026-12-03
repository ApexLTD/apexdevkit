SELECT
    [apid],
    [clr],
    [pid]
FROM [test].[apples]
WHERE [apid] = %(apid)s
REVERT
