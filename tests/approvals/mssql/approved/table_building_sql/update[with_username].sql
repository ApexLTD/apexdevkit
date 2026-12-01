EXECUTE AS USER = 'test'
UPDATE [test].[apples]
SET
    clr = %(clr)s
WHERE [apid] = %(apid)s
REVERT
