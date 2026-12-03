SELECT
    [apid],
    [clr],
    [pid],
    [kingdom],
    [manager],
    [created_at]
FROM [test].[apples]
WHERE [apid] = %(apid)s
REVERT
