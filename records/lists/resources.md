# Resource

Generated from the chapter records by `python -m alphalab.records`: do not edit. Change the record instead.

## Accepted

### Quantpedia

A catalogue of published trading strategies, each with its paper. Part of it is free, the rest needs a subscription. Useful for checking whether an idea is already public
and since when, because only the years after publication are a fair test.

- Source: QT ch. 2, Table 2.1 ([record](../qt-02.md))
- Helps with: strategy
- Kind: website
- Access: free
- Link: https://quantpedia.com
- Link status: works

### Quantocracy

A daily list of new posts from trading research blogs. The table names its Twitter account; this is its website.

- Source: QT ch. 2, Table 2.1 ([record](../qt-02.md))
- Helps with: strategy
- Kind: website
- Access: free
- Link: https://quantocracy.com
- Link status: works

### SSRN

Early versions of finance papers, searchable by title and abstract. Use it to read the paper behind an idea: which years it
tested, what costs it charged, and when it became public. Papers here need not have been reviewed by anyone.

- Source: QT ch. 2, Table 2.1 ([record](../qt-02.md))
- Helps with: strategy
- Kind: website
- Access: free
- Link: https://www.ssrn.com
- Link status: works

### Flirting with Models

Long interviews with people who build and run quantitative strategies, still active in December 2026. The company's older
research blog is at https://blog.thinknewfound.com; its last post is from August 2023. The host sells funds, so treat both
as a source of ideas, not evidence.

- Source: QT ch. 2, Table 2.1 (the link there now shows only the fund company; this is the show's own site) ([record](../qt-02.md))
- Helps with: both
- Kind: website
- Access: free
- Link: https://www.flirtingwithmodels.com
- Link status: works

### The author's blog

Posts by the author of QT, who also co-wrote HOAIT. Look here for later views on a topic from either book. The newest post
found is from November 2025. The author also sells services, so check any claim about them.

- Source: QT ch. 2, Table 2.1 ([record](../qt-02.md))
- Helps with: both
- Kind: website
- Access: free
- Link: https://epchan.blogspot.com
- Link status: works

### Sharadar US stock prices

Daily US prices from December 1997, delisted companies included. Its pages, read on 2026-12-23, give these terms for personal use
and full history: prices alone $299 a year, or $499 with fundamentals and the dates and types of company filings. A yearly plan
lets you keep what you downloaded. The open is the "official exchange opening price"; the pages do not say if that is the auction.
They do not say why or when a company was delisted, so the loss at the end of a failed company needs checking.

Norgate Platinum costs $630 a year and goes back to 1990. Its open is the first price from any venue, which is wrong for H4, and
exported data must be deleted when the subscription ends. EODHD costs $199 a year but does not say how far back delisted companies go.

- Source: QT ch. 3, Table 3.1 ([record](../qt-03.md))
- Helps with: platform
- Kind: dataset
- Access: paid
- Link: https://sharadar.com
- Link status: works

### Blueshift

QuantInsti's website for backtests and live trading, in Python or with a visual builder. Free minute prices: US stocks and ETFs
and ten currency pairs from July 2008, crypto from 2018. The US list is the 1,000 most traded, rebuilt every quarter, and a stock
can be traded only while it is on the list. That is the right way to build it, but the page does not say whether companies that
later failed are kept. Ask that, or look for a known failure, before trusting a US result. Its crypto data does leave them out,
by its own account. QuantConnect, which the same part of the chapter describes, goes back to 1998 and says it includes them.

- Source: QT ch. 3, Blueshift; its datasets page, read on 2027-01-01 ([record](../qt-03.md))
- Helps with: platform
- Kind: software
- Access: free
- Link: https://blueshift.quantinsti.com
- Link status: works

### Yahoo Finance prices

Daily prices adjusted for splits and dividends, one symbol at a time, without the companies that disappeared. The table calls it
free. Looking still is, but Yahoo's help page (read on 2027-01-01) now asks for a Gold subscription to download a file. Fine for
ETFs; for single stocks it flatters a test.

- Source: QT ch. 3, Table 3.1 ([record](../qt-03.md))
- Helps with: platform
- Kind: dataset
- Access: free
- Link: https://finance.yahoo.com
- Link status: works

### AlgoSeek

Every trade and quote, and minute bars, for US stocks since 2007, plus futures and options. The table calls it moderately priced,
but its 2026 price list starts far above our budget: $1,000 a month for delayed minute bars, $1,500 for trades and quotes, and at
least 12 months. Rented data must be deleted at the end. QuantConnect serves AlgoSeek's US prices on its own site, which is the
cheap way to use them.

- Source: QT ch. 3, Table 3.1 ([record](../qt-03.md))
- Helps with: platform
- Kind: dataset
- Access: paid
- Link: https://www.algoseek.com
- Link status: works

### CSI Data

End-of-day prices for stocks and futures; currencies come with the futures. Delisted US stocks are an extra package, sold by the
year. Ordinary plans give 5 years of history on a monthly plan and 10 on a yearly one; the Gold packages give 30. The pages read
on 2027-01-01 show no price for the data. A possible alternative to Sharadar, above all if we ever need daily futures.

- Source: QT ch. 3, Table 3.1 ([record](../qt-03.md))
- Helps with: platform
- Kind: dataset
- Access: paid
- Link: https://www.csidata.com
- Link status: works

### CRSP US stock prices

The database most academic papers on US stocks use: from 1926, with failed companies and the reason each one left. The table calls
it expensive and updated monthly. Morningstar bought it in February 2026, so the book's address now leads there. Universities often
give access through a service called WRDS; a student should ask the library before anyone pays.

- Source: QT ch. 3, Table 3.1 ([record](../qt-03.md))
- Helps with: platform
- Kind: dataset
- Access: paid
- Link: https://indexes.morningstar.com/research-data-products
- Link status: works

### Tick Data

Every trade and quote for US stocks since 1993, and over 280 futures. No price is shown; you ask for one. The chapter lists it in
the table, yet names it in the text among the sellers too expensive for individuals. Not for us unless an idea needs seconds.

- Source: QT ch. 3, Table 3.1 ([record](../qt-03.md))
- Helps with: platform
- Kind: dataset
- Access: paid
- Link: https://www.tickdata.com
- Link status: works

### Interactive Brokers price history

Prices through the broker's own software, for account holders. The table lists it for currencies. Its documentation says it has no
prices for stocks that no longer trade, so a stock test on it has survivorship bias. Other limits: no bars of 30 seconds or less
older than six months, and futures only until two years after they expire. Most live data costs extra by the month; whether
currency history is free of that was not confirmed. Only the user can open the account.

- Source: QT ch. 3, Table 3.1 ([record](../qt-03.md))
- Helps with: platform
- Kind: dataset
- Access: free
- Link: https://www.interactivebrokers.com
- Link status: works

### MATLAB and its add-ons

The author's preferred language for backtests, with paid toolboxes for statistics and econometrics. The chapter also names
https://undocumentedmatlab.com for live trading, the free statistics functions at http://spatial-econometrics.com, and a free
downloader for Yahoo prices at https://github.com/Lenskiy/market-data-functions. The lab is in Python, so we need none of them;
they matter only for running the book's MATLAB code.

- Source: QT ch. 3, MATLAB ([record](../qt-03.md))
- Helps with: platform
- Kind: software
- Access: paid
- Link: https://www.mathworks.com
- Link status: works

### Python for Data Analysis

Wes McKinney's book on pandas, the Python package the lab keeps its prices in. McKinney created pandas. The chapter cites the 2017
edition; the newer third edition can be read free on this site. Look here when a line of the lab's code is hard to follow.

- Source: QT ch. 3, Python ([record](../qt-03.md))
- Helps with: platform
- Kind: book
- Access: free
- Link: https://wesmckinney.com/book/
- Link status: works

### Reproducible Finance with R

Jonathan Regenstein's 2018 book on portfolio analysis in R. The chapter recommends it for learning R. The lab does not use R. The
site for its code, reproduciblefinance.com, did not answer on 2027-01-01.

- Source: QT ch. 3, R ([record](../qt-03.md))
- Helps with: platform
- Kind: book
- Access: paid
- Link: https://www.routledge.com/p/book/9781138484030
- Link status: works

### The book's code and data

Price files and code for the book's examples in Excel, MATLAB, Python and R. Needed to rerun an example on the author's own numbers,
which we have not done. The page answers, but the files were not opened.

- Source: QT ch. 3, Example 3.4 ([record](../qt-03.md))
- Helps with: both
- Kind: dataset
- Access: free
- Link: https://epchan.com/book
- Link status: works

### Pseudo-Mathematics and Financial Charlatanism

Bailey, Borwein, López de Prado and Zhu, 2014. Shows how few tries it takes to find a good-looking backtest in pure noise, and how
long a test must be for the number of tries. The chapter gives this paper for the deflated Sharpe ratio, the measure our pass rule
uses. That formula is in another 2014 paper, by Bailey and López de Prado: "The Deflated Sharpe Ratio".

- Source: QT ch. 3, Data-Snooping Bias ([record](../qt-03.md))
- Helps with: platform
- Kind: paper
- Access: free
- Link: https://ssrn.com/abstract=2308659
- Link status: not checked

### The Sharpe Ratio Efficient Frontier

Bailey and López de Prado, 2012. How sure can you be of a Sharpe ratio, given the length of the record and how uneven its returns
are? It is the source of the probabilistic Sharpe ratio, and of how long a record must be to prove a given Sharpe.

- Source: QT ch. 3, Data-Snooping Bias ([record](../qt-03.md))
- Helps with: platform
- Kind: paper
- Access: free
- Link: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=1821643
- Link status: not checked

### What Happened to the Quants in August 2007?

Khandani and Lo. The source of the one-day reversal rule in Example 3.7, which is our H2. It argues that many funds held the same
trades, and that one large forced sale made them all lose together within days. Read it for that risk: a backtest does not show who
else holds your positions. The book's link is dead; this is the 2011 version at MIT.

- Source: QT ch. 3, Example 3.7 ([record](../qt-03.md))
- Helps with: strategy
- Kind: paper
- Access: free
- Link: https://dspace.mit.edu/handle/1721.1/108275
- Link status: works

### The Sharpe Ratio, by William Sharpe

The 1994 paper by the ratio's inventor. The chapter cites it for turning a monthly Sharpe into a yearly one, which is right only if
one month's return says nothing about the next. The book links to the journal; this is the author's free copy.

- Source: QT ch. 3, Example 3.4 ([record](../qt-03.md))
- Helps with: platform
- Kind: paper
- Access: free
- Link: https://web.stanford.edu/~wfsharpe/art/sr/sr.htm
- Link status: works

### FINRA notice on intraday margin

The rule that replaced the $25,000 minimum, with its dates.

- Source: QT ch. 4, Business Structure (found while checking it, not named in the book) ([record](../qt-04.md))
- Helps with: strategy
- Kind: website
- Access: free
- Link: https://www.finra.org/rules-guidance/notices/26-10
- Link status: works

### BrokerCheck

Complaints and penalties for US brokers. A firm that is not listed there is a warning in itself.

- Source: QT ch. 4, Choosing a Brokerage or Proprietary Trading Firm ([record](../qt-04.md))
- Helps with: platform
- Kind: website
- Access: free
- Link: https://brokercheck.finra.org
- Link status: works

### Ken French's data library

Daily returns of the market, size, value and momentum factors. With them you can ask whether a strategy earns
anything that a plain mix of these would not.

- Source: QT ch. 7, Factor Models ([record](../qt-07.md))
- Helps with: platform
- Kind: dataset
- Access: free
- Link: https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library.html
- Link status: works

### QuantConnect's free plan

Tests run on their servers, on daily, hourly or minute prices, with no stated limit on their number. Their main US stock data goes back
to 1998 and includes delisted companies. The data page lists its use on their servers as free. One catch:
a free test may place at most 10,000 orders. H4 trades far more than that. The prices themselves cannot be taken away for free.

- Source: HOAIT ch. 1, Assets and Derivatives; its pricing and data pages, read on 2026-12-23 ([record](../hoait-01.md))
- Helps with: platform
- Kind: software
- Access: free
- Link: https://www.quantconnect.com/pricing
- Link status: works

## Proposed, not reviewed yet

Nothing yet.
