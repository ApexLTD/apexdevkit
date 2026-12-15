INSERT
INTO [test].[apples]
(
    [uuid],
    [clr]
)
VALUES (
    %(uuid)s,
    %(clr)s
);
SELECT
    [apid] AS apid,
    [uuid] AS uuid,
    [clr] AS clr
FROM [test].[apples]
WHERE [apid] = SCOPE_IDENTITY()
