# Standards for reviews

Read while reviewing, not while building. These are judgement calls. What a tool can check is left to the tests, the records
checker and the push checks.

- **Expected values come from outside the code.** A test's expected number is worked out by hand, with the working in a comment,
  or comes from a published source. A test that repeats the code's own sum proves nothing.
- **A safety test has caught a planted fault.** This covers tests against look-ahead, sealed data, lost tries and wrong numbers.
  The planted fault is kept as a test or named in the ticket's closing comment.
- **Comparisons are fair.** Both sides have the same days, costs and sizes of move, and about as many positions. If not, the text
  says which side that favours.
- **The rules can be rebuilt from their text alone.** A registered idea says what happens in every case the code decides.
- **Words match the code as it is today.** A sentence about what the lab does is checked against the code, not the plan.
- **Every Sharpe has its number of days and its 90% range.**
- **Positions on real prices go through our backtester**, so the log of tries sees them. If one cannot, the text says so and its
  tries are added by hand.
