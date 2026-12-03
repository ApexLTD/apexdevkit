INSERT
INTO [test].[apples]
(
    [apid],
    [clr],
    [pid],
    [kingdom],
    [manager]
)
VALUES (
    %(apid)s,
    %(clr)s,
    %(pid)s,
    %(kingdom)s,
    %(manager)s
);
SELECT
    [apid] AS apid,
    [clr] AS clr,
    [pid] AS pid,
    [kingdom] AS kingdom,
    [manager] AS manager,
    [created_at] AS created_at
FROM [test].[apples]
WHERE ([apid] = %(apid)s AND pid > 5 AND ([manager] = %(manager_filter_0)s OR [manager] = %(manager_filter_1)s))
REVERT
