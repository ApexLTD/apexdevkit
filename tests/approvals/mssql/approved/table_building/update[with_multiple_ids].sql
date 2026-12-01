UPDATE [test].[apples]
SET
    uuid = None, clr = red
WHERE ([apid] = 1 OR [uuid] = 1)
REVERT
