SELECT
    [apid],
    [uuid],
    [clr]
FROM [test].[apples]
WHERE [apid] = %(apid)s
REVERT
