# HOAIT ch. 6, examples 16-19: Applied Machine Learning

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

Language models reading news, a network that looks for chart patterns, and two ready-made models.

Terms used below. **Sentiment**: a score for how good or bad a text sounds. **Fine-tuning**: training a ready-made
model a little further on your own data.

## Not read

- The figures, including every results sheet.
- The book's text of these examples, apart from the openings of 16 and 19. The page tool would not return it. I read the published programs, their notes and printed output instead.

## Entries

### Lesson: Bad news gets worse, so buy?
- Source: ch. 6, Example 16, published code
- Helps with: platform
- Status: accepted

The program trades on the change in a sentiment score from -10 to 10. It measures the change as (new - old) / old,
buys when that is not negative, and sells short when the score and the change are both negative. The score goes from
-2 to -4. What does it do?

### Lesson: 99.9% accurate at what?
- Source: ch. 6, Example 17
- Helps with: both
- Status: accepted

A network is trained on 100,000 drawn "head and shoulders" patterns and 100,000 random walks. It tells them apart
99.9% of the time on unseen examples, then trades one currency pair. What has the 99.9% shown about making money?

### Claim to check: FinBERT buys on good news
- Source: ch. 6, Example 19, published code
- Helps with: strategy
- Status: accepted
- Proposed check: compare the order of labels in the program with the model's own settings file

The model's own file lists its labels as positive, negative, neutral. The program reads them as negative, neutral,
positive. So it buys when "neutral" scores higher than "positive". The result says nothing about news. The second
version, which is fine-tuned, uses its own order throughout but starts from a model that has another, and it is judged
on the articles it was just trained on.

### Claim to check: Chronos can choose a portfolio
- Source: ch. 6, Example 18
- Helps with: strategy
- Status: accepted
- Proposed check: compare it with an equal mix of the same five stocks, on dates after the model was released

The notes warn that the model may have been trained on the years it is tested on. The program then picks the weights
with the best Sharpe on the forecast path. A middle forecast is very smooth, so its Sharpe is far too high and small
differences decide everything. The fine-tuned version takes three training steps, which changes almost nothing.

### Strategy idea: Trade on news scored by a language model
- Source: ch. 6, Examples 16 and 19
- Helps with: strategy
- Status: rejected
- Market: large US stocks
- Data needs: news with the time each item was published, for many years
- Costs: 5 bp each way, plus the fee for the news and the model
- Likely biases: a model trained after the test period already knows what happened

Good news leads to a further rise because investors read it slowly.

Rejected: a clean test needs years of dated news from after the model was trained, which we do not have. The slow
reaction itself is covered by the accepted idea on earnings news, which needs no language model.

## Exercise

Write a two-line test for a sentiment signal: one made-up case where the news gets better, one where it gets worse. Do
it for scores above and below zero.

## Answers

### Bad news gets worse, so buy?

It buys. The change is (-4 + 2) / -2 = +1, which counts as an improvement. When the score rises from -4 to -2 the
result is -0.5, and the program sells short. Below zero every direction is reversed. The test also covers one stock
for four months, so its result would mean little even without the mistake.

For the project: use plain differences for anything that can be negative, and give each signal a test with a known right answer.

Exercise: with the book's formula, 2 to 4 gives +1 and 4 to 2 gives -0.5, both right. From -4 to -2 it gives -0.5 and from -2 to -4 it gives +1, both wrong. The plain difference gets all four right.

### 99.9% accurate at what?

Only that drawings of this shape differ from random walks. One number does nearly as well: how high the middle stands
above the ends, minus the gap between the ends. It separates them 99.7% of the time. Nobody tested whether prices fall
after the pattern. In 12 years of real prices the search printed three finds at 80% confidence, too few to learn
anything.

For the project: two separate questions for each pattern. Can we find it, and does the price do anything afterwards?
Only the second one pays.
