SELECT
    [apid],
    [clr],
    [pid],
    [kingdom],
    [manager]
FROM [test].[apples]
WHERE ([apid] = %(apid)s AND pid > 5 AND ([manager] = %(manager_filter_0)s OR [manager] = %(manager_filter_1)s))
REVERT
