UPDATE [test].[apples]
SET
    uuid = some random uuid, clr = red
WHERE ([apid] = 1 OR [uuid] = 1)
REVERT
