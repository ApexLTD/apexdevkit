EXECUTE AS USER = 'test'
SELECT
    [apid],
    [clr]
FROM [test].[apples]
WHERE [apid] = %(apid)s
REVERT
