# HOAIT ch. 7: Better Hedging with Reinforcement Learning

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

A network that learns how many shares to hold against a sold call option, first from a formula and then from market
prices.

Terms used below. **Call option**: the right to buy a share at a set price, the strike. **Delta**: how much the
option's price moves when the share moves by one dollar, between 0 and 1 for a call. **Hedging**: holding shares so
that the two moves cancel out.

## Not read

- The figures, which hold all the results. The text around them and the published program were read.

## Entries

### Lesson: A delta that hardly moves
- Source: ch. 7, Generating Training Data Using Black-Scholes; published code
- Helps with: platform
- Status: accepted

A call has 60 trading days left. With the share 20% below the strike the program says delta is 0.42, and 20% above it
says 0.58. What should the two numbers be close to, and how would you notice without knowing the formula?

### Lesson: A cost that pays you back
- Source: ch. 7, Refinement with Real Data; published code
- Helps with: platform
- Status: accepted

The program charges 1% of the change in the number of shares: 1% times (new - old). You hold 0.6 of a share and go
down to 0.5. What does it charge?

### Lesson: Tested on its own homework
- Source: ch. 7, Results; published code
- Helps with: both
- Status: accepted

The network is tuned on Apple prices up to 17 February 2024. The test compares it with three other hedges, on one
option, from 19 December 2023 to 17 February 2024. The book says it beats them all. What is that worth?

### Strategy idea: Sell options and hedge them well
- Source: ch. 7, the whole method
- Helps with: strategy
- Status: rejected
- Market: options on large US stocks
- Data needs: daily option prices for many years, which we do not have
- Costs: wide spreads on options, plus trading the shares every day
- Likely biases: many small gains hide a rare large loss

Selling options leads to a small steady profit because buyers pay extra for protection. The cause is my addition, the
chapter only covers hedging.

Rejected: no option data, and a hedge is not a source of profit by itself.

## Exercise

Write down three cases where you know a call's delta without any formula. Turn each one into a test.

## Answers

### A delta that hardly moves

Close to 0 and close to 1. For a share moving 30% a year the right numbers are 0.09 and 0.92. Far below the strike the
option is nearly worthless, far above it moves like the share. The program leaves out a division, by volatility times
the square root of time, and puts a daily volatility next to time in years. So its answer stays near one half.

I hedged 20,000 made-up price paths with each. The spread of the final result was 10.1 dollars a share without a
hedge, 4.1 with the program's delta, and 0.7 with the right one. The network learns the wrong delta first, and the
"delta hedging" it is later compared with is wrong in the same way. So the chapter does not show that the method beats
ordinary hedging.

For the project: every formula gets tests at its extremes, where the answer is known without the formula.

### A cost that pays you back

Minus 0.1%: it pays you for selling. The cost should use the size of the change, without its sign. The network is
trained with this rule, and the comparison at the end uses it too.

For the project: our costs use the absolute change. A test should show that buying and then selling costs money twice.

### Tested on its own homework

Very little. The test days are part of the training days, there is one option, and it lasts two months. The network is
also punished only when the total falls, not when it rises. So it can learn to lean towards whatever made money in
those weeks. The book notes that it holds fewer shares than delta says, while Apple was falling for part of the time.
That fits.

For the project: a hedge is judged by how little the total moves, up or down, on dates it has never seen.
