SELECT
    [apid],
    [uuid],
    [clr]
FROM [test].[apples]
WHERE ([apid] = 1 OR [uuid] = 1)
REVERT
