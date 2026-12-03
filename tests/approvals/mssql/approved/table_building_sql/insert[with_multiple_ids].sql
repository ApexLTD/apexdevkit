INSERT
INTO [test].[apples]
(
    [apid],
    [uuid],
    [clr]
)
VALUES (
    %(apid)s,
    %(uuid)s,
    %(clr)s
);
SELECT
    [apid] AS apid,
    [uuid] AS uuid,
    [clr] AS clr
FROM [test].[apples]
WHERE [apid] = %(apid)s
REVERT
