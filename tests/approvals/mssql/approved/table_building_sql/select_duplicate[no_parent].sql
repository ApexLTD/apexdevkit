SELECT
    [apid],
    [clr],
    [pid],
    [kingdom],
    [manager]
FROM [test].[apples]
WHERE [apid] = %(apid)s
REVERT
