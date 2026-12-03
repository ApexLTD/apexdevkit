EXECUTE AS USER = 'test'
INSERT
INTO [test].[apples]
(
    [apid],
    [clr]
)
VALUES (
    %(apid)s,
    %(clr)s
);
SELECT
    [apid] AS apid,
    [clr] AS clr
FROM [test].[apples]
WHERE [apid] = %(apid)s
REVERT
