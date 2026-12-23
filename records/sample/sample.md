# SAMPLE: a made-up record that shows every entry type

Nothing here comes from either book. The market, the numbers and the sources are invented.

## Not read

The two charts in the section on fees would not load.

## Entries

### Lesson: Fees against edge
- Source: ch. 0, Fees
- Helps with: both
- Status: accepted

A lemonade stand earns 4 cents a cup before fees and pays 3 cents a cup in fees. If it sells twice as many cups at
the same prices, does the share of its earnings lost to fees change?

### Strategy idea: Lemons after a frost
- Source: ch. 0, Weather
- Helps with: strategy
- Status: proposed
- Market: lemon futures (invented)
- Data needs: daily prices and frost warnings, with the time each warning was published
- Costs: 10 bp each way, more on frost days
- Likely biases: warnings may have been revised later; few frosts, so a small sample

A rise in frost warnings leads to higher lemon prices the next day because growers hold back stock until they have
counted the damage.

### Strategy idea: Buy lemons on Tuesdays
- Source: ch. 0, Weather
- Helps with: strategy
- Status: rejected
- Market: lemon futures (invented)
- Data needs: daily prices
- Costs: 10 bp each way
- Likely biases: one weekday picked out of five after seeing the results

A change in the weekday leads to higher prices because Tuesday did best in the table.

### Skill candidate: Compare a table with its summary
- Source: ch. 0, Results
- Helps with: platform
- Status: proposed
- Expected uses: 6 (every chapter with a results table)

Read the table first, write down what it shows, and only then read the author's summary of it.

### Claim to check: Lemonade sales double in hot weeks
- Source: ch. 0, Results
- Helps with: strategy
- Status: proposed
- Proposed check: compare hot and cool weeks in the same month, over at least five summers

The claim rests on one summer, and that summer also had a street fair.

### Resource: Frost warning archive
- Source: ch. 0, Further reading
- Helps with: strategy
- Status: accepted
- Kind: dataset
- Access: free
- Link: https://example.com/frost
- Link status: not checked

Daily warnings by region. Would supply the data for the frost idea.

### Decide later: Which lemon price to use
- Source: ch. 0, Weather
- Helps with: platform
- Status: proposed
- Settled by: finding out whether the closing price can really be traded
- Revisit: before any idea on lemons is tested

The farm-gate price and the market price differ on frost days.

## Exercise

Work out the fee per cup at which the stand stops earning anything. Then do the same for H3 with `diagnose.py`.

## Answers

### Fees against edge

No. Earnings and fees both double, so fees still take three quarters. Selling more helps only if the fee per cup falls.

For the project: give every result before and after fees, on the same line.
