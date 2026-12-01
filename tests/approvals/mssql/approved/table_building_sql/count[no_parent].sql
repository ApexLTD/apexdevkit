SELECT count(*) AS n_items
FROM [test].[apples]
WHERE (pid > 5 AND ([manager] = %(manager_filter_0)s OR [manager] = %(manager_filter_1)s))
REVERT
