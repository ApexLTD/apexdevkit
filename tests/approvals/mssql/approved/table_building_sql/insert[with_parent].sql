INSERT
INTO [test].[apples]
(
    [apid],
    [clr],
    [pid]
)
VALUES (
    %(apid)s,
    %(clr)s,
    %(pid)s
);
SELECT
    [apid] AS apid,
    [clr] AS clr,
    [pid] AS pid
FROM [test].[apples]
WHERE ([apid] = %(apid)s AND [pid] = %(pid)s)
REVERT
