INSERT
INTO [test].[apples]
(
    [apid], [uuid], [clr]
)
VALUES (
    1, None, red
);
SELECT
    [apid] AS apid, [uuid] AS uuid, [clr] AS clr
FROM [test].[apples]
WHERE [apid] = 1
REVERT
