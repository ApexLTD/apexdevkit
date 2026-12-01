UPDATE [test].[apples]
SET
    clr = red
WHERE ([apid] = 1 AND [pid] = test)
REVERT
