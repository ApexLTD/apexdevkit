SELECT
    [apid],
    [clr],
    [pid]
FROM [test].[apples]
WHERE [pid] = %(pid)s
ORDER BY apid
REVERT
