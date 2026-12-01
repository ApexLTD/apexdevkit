UPDATE [test].[apples]
SET
    clr = %(clr)s,
    pid = %(pid)s,
    kingdom = %(kingdom)s,
    manager = %(manager)s
WHERE ([apid] = %(apid)s AND pid > 5 AND ([manager] = %(manager_filter_0)s OR [manager] = %(manager_filter_1)s))
REVERT
