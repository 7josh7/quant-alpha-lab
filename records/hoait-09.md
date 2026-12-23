# HOAIT ch. 9: Application of Large Language Models and Generative AI in Trading

Judged by the agent on 2026-12-23, at the user's request. The user has not reviewed it.

Language models as assistants that read and summarise company reports. The chapter does not trade on them.

Terms used below. **Prompt**: the instruction you give the model. **Retrieval**: a program first finds the relevant
passages in your documents, then gives only those to the model.

## Not read

- The figures, which are mostly screenshots of Amazon's website.

## Entries

### Lesson: A quarter became a year
- Source: ch. 9, Example 1 and Summarization
- Helps with: both
- Status: accepted

The report says Marriott expects revenue per room to grow 4% to 5% in the first quarter of 2024. Asked about the whole
year, the model says 3% to 5% in one answer and 4% to 5% in the next two. The book calls the last answer the best one.
What does it praise, and what did it not check?

### Lesson: It agrees with whoever you say you are
- Source: ch. 9, Summarization, Prompt 2
- Helps with: both
- Status: accepted

The second prompt tells the model to be a hedge fund manager and to stress superior results and good prospects. The
answer lists no risks, although the report has a section on them. Why is that a poor way to do research?

### Claim to check: Asking for steps gives better analysis
- Source: ch. 9, Prompt Engineering in Practice
- Helps with: platform
- Status: accepted
- Proposed check: ask for 50 figures from filings whose values are known, with and without steps, and count the errors

The chapter judges answers by how complete and well argued they sound. It never counts errors.

### Resource: Lists that rank language models
- Source: ch. 9, Table 9.1
- Helps with: both
- Status: rejected
- Kind: websites
- Access: free
- Link: the book gives short links only; not followed
- Link status: not checked

Rejected: models and rankings have changed many times since June 2024, and we need no such model now.

### Decide later: Use a language model to read filings?
- Source: ch. 9, Question Answering Using a Retrieval Augmented Application
- Helps with: strategy
- Status: accepted
- Settled by: whether an idea needs text that no table offers
- Revisit: when the earnings news idea is tested

The setup in the book costs about $7,300 a month if left running. We would not need it: earnings dates and figures
exist as tables. A model may also know what happened after the filing, which spoils any backtest before its training
date.

## Exercise

Give a language model a page of an annual report and ask for five numbers. Check each one, including its period and
its unit.

## Answers

### A quarter became a year

It praises order, completeness and tone. It did not go back to the report. The 4% to 5% belongs to one quarter, and
the book's own summary of the same report says so. An investor would build the whole year's estimate on it.

For the project: a number from a model counts only with the sentence it came from, and a check that the sentence says
it.

### It agrees with whoever you say you are

The prompt asked for a sales pitch and got one. The risks were left out because you asked for the bright side. The
same happens when you ask a model whether your strategy is good.

For the project: ask for the strongest case against an idea. I do that for every idea here before I accept it.
