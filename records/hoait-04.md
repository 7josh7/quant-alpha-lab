# HOAIT ch. 4: Dataset Preparation

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

A tour of cleaning and testing tools, all on invented data. Several examples would mislead you if copied to market data.

Before you run the published programs: 21 of the 71 Python files, all in chapters 4 and 5, do not start as published. Dashes,
spaces and quotes were turned into typographic ones. Retype those characters first.

Terms used below. **Overfitting**: learning the noise of old data. **z-score**: distance from the average in standard deviations.
**Hurst exponent**: near 0 a series is pulled back, near 0.5 it wanders, above 0.5 it trends.

## Not read

- The figures, which the page tool returns only as captions.
- The linked help pages for the Python tools.

## Entries

### Lesson: 74% right on pure noise
- Source: ch. 4, Splitting of Dataset
- Helps with: both
- Status: accepted

I made price series that wander at random and asked a random forest whether each would be higher in 20 days. Split the way
the chapter shows, it was right 74% of the time. Nothing in the data can be predicted. How is that possible?

### Lesson: The outlier rule that never fires
- Source: ch. 4, Using Z-score to Identify Outliers
- Helps with: platform
- Status: accepted

Ten prices sit near 100, except one of 500. The chapter flags it because its z-score is 2.84, above 2. It also
mentions a stricter limit of 3. How large would the bad price have to be to pass 3?

### Lesson: Half of the spread is missing
- Source: ch. 4, Identification of Cointegrated Time Series
- Helps with: platform
- Status: accepted

The chapter measures the Hurst exponent of a spread that swings around zero. The tool needs positive numbers, so the program
first deletes every value that is not. It reports 0.31 and calls the pair ideal. What did it measure?

### Claim to check: A perfect test score shows overfitting
- Source: ch. 4, Splitting of Dataset
- Helps with: platform
- Status: accepted
- Proposed check: work out how often a model that is right 97.2% of the time gets 36 out of 36

The wine example scores 97.2% in cross-validation and 100% on one test of 36 wines. The book sees a sign of overfitting. A
model with a true rate of 97.2% gets a perfect 36 about 36% of the time, so the score shows only that 36 is few. Overfitting
shows as a good score on training data and a poor one on test data.

### Claim to check: Fractional differencing is the recommended method
- Source: ch. 4, Transforming Time Series Features to Stationary
- Helps with: platform
- Status: rejected
- Proposed check: none until an idea needs it

It turns a price into a steadier series while keeping some memory of its level. The program picks the first amount of
differencing that passes a test on the whole sample, so the choice sees the future.

Rejected: no idea on our list uses price levels as input. Returns and ranks do the job.

## Exercise

Repeat the noise test. Make a random price series, build inputs from past returns, and predict the direction over 20 days. Split
once at random and once by date, with a gap of 20 days between the parts. Compare the two scores.

## Answers

### 74% right on pure noise

A random split puts Tuesday in training and Wednesday in the test. Their 20-day futures share 19 days, so the model
has nearly seen the answer and only needs to recognise the neighbouring day. With a split by date and a 20-day gap, the
score was 49%.

For the project: split by date, leave a gap as long as the prediction reaches, and run any new model on random prices first.
It must score about 50%.

### The outlier rule that never fires

No price is large enough. The bad price also inflates the standard deviation it is measured against. With ten values the
z-score can never exceed 2.85. You need at least 11 values before 3 is possible at all.

For the project: measure outliers against the median, or leave the suspect value out when you compute the spread. Our
own volatility inputs already use only earlier days.

### Half of the spread is missing

A different series. The program dropped 48% of the values and joined the rest, so days that were far apart became neighbours.
My own estimate on the full spread is about 0, which is right for pure noise around zero. The conclusion survives, the
number does not. The pair was also built to come back, so finding it ideal proves only that the tool can see what was put in.

For the project: a step that deletes data must report how much it deleted.
