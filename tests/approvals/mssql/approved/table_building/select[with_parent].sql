SELECT
    [apid],
    [clr],
    [pid]
FROM [test].[apples]
WHERE ([apid] = 1 AND [pid] = test)
REVERT
