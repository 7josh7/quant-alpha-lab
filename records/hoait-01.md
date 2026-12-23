# HOAIT ch. 1: Foundations of Capital Markets

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

A tour of how US markets work and how QuantConnect names their parts. Most of it is background; three things matter to us.

The book's introduction says the settings of its examples were chosen to show good performance. So read every result in it as a
demonstration, not as evidence.

Terms used below. **Round lot**: the standard trading unit. **Share class**: one of several stocks issued by the same company.

## Not read

- The nine figures, which the page tool returns only as captions.
- The linked QuantConnect help pages, except the pricing and data pages named below.

## Entries

### Lesson: Two Googles before 2014
- Source: ch. 1, Security Identifiers
- Helps with: platform
- Status: accepted

Google's class C shares began trading in 2014, and the old shares changed ticker from GOOG to GOOGL. Our stock file has
prices for both names from August 2004. What is wrong with that, and what would it do to a strategy that ranks stocks?

### Claim to check: The best quote leaves out orders under 100 shares
- Source: ch. 1, Market Mechanics
- Helps with: platform
- Status: rejected
- Proposed check: read the current SEC rule

This was the rule when the book was written. Since 3 November 2025 the round lot is 100 shares only up to $250 a share. It is
40 shares up to $1,000, 10 up to $10,000 and 1 above that. The chapter's count of 11 stock exchanges is also out of date.

Rejected: checked, and it changes nothing in tests that use daily prices.

### Resource: QuantConnect's free plan
- Source: ch. 1, Assets and Derivatives; its pricing and data pages, read on 2026-12-23
- Helps with: platform
- Status: accepted
- Kind: software
- Access: free
- Link: https://www.quantconnect.com/pricing
- Link status: works

Tests run on their servers, on daily, hourly or minute prices, with no stated limit on their number. Their main US stock data goes back
to 1998 and includes delisted companies. The data page lists its use on their servers as free. One catch:
a free test may place at most 10,000 orders. H4 trades far more than that. The prices themselves cannot be taken away for free.

### Decide later: Use QuantConnect as the test without missing companies?
- Source: ch. 1, Assets and Derivatives
- Helps with: platform
- Status: accepted
- Settled by: the user opening a free account, and one small test that shows a known failed company in the data
- Revisit: when study 5 has run

It could replace the paid price file for ideas that trade monthly or on events. It would also be a real second test, since
their program, prices and cost model share nothing with ours.

On 2026-12-23 the user opened a free account and chose to use it now, before any idea passed. Study 5 tests H9 there, because study 4
could not test it on companies that failed. This is not a second test: H9 did not pass the first. An agent may not work the
website, and the free plan has no official connection for one, so the user starts each run.

## Exercise

Load the stocks with `data.load("stocks", "dev")`. Compare the daily returns of GOOG and GOOGL. On how many days are they
the same, and when does that stop?

## Answers

### Two Googles before 2014

There was one stock, so the file invented a second one, probably by applying the 2014 split backwards to both names. A
ranking strategy buys or sells the same company twice, and each count of 300 stocks holds 299 real ones.

Exercise: the returns match on 2,416 of 2,861 days. The match ends in 2014. No other pair in the file does this. The effect
is small, about one position in 300, but it is an error we can remove.

For the project: drop GOOG before 3 April 2014, the first day class C traded. Done on 2026-12-23. No verdict changed.
Records written before that day quote lab numbers that can differ from the current files in `results/` by a few hundredths.
