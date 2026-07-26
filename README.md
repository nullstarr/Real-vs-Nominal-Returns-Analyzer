# Real vs Nominal Returns Analyzer

A desktop tool that compares the **nominal** price performance of any stock, index, or commodity against its **inflation-adjusted ("real") performance** over a custom date range — in either USD or EUR terms.

The core question it answers: *did this asset actually beat inflation, or did it just look profitable in nominal terms?*

## Features

- **Any ticker you want** — free-text input, comma-separated, using standard Yahoo Finance symbols
- **Custom date range** — analyze any period you choose
- **USD or EUR inflation basis** — switches between US CPI and Euro Area HICP
- **Side-by-side charts** — nominal performance vs. real (inflation-adjusted) performance, both indexed to 100 for easy comparison
- **Summary table** — nominal return, real return, and total inflation over the period, per ticker

## Data Sources

- **Prices**: Yahoo Finance, via `yfinance`
- **US inflation**: CPI-U, All Items (FRED series `CPIAUCSL`)
- **Euro area inflation**: HICP, All Items (FRED series `CP0000EZ19M086NEST`)

Both inflation series are pulled through `pandas-datareader`'s free FRED interface — no API key required.

## Installation

```bash
pip install customtkinter yfinance pandas pandas-datareader matplotlib
```

## Usage

```bash
python inflation_adjusted_returns.py
```

1. Enter one or more tickers (see examples below)
2. Choose the inflation basis (USD or EUR)
3. Set a start and end date (format: `YYYY-MM-DD`)
4. Click **Run Analysis**

## Example Symbols to Try

Yahoo Finance uses different symbol conventions depending on asset type. Some examples:

### Stock Indices
| Symbol | Index |
|---|---|
| `^GSPC` | S&P 500 |
| `^DJI` | Dow Jones Industrial Average |
| `^IXIC` | NASDAQ Composite |
| `^GDAXI` | DAX (Germany) |
| `^FTSE` | FTSE 100 (UK) |
| `^N225` | Nikkei 225 (Japan) |

### Individual Stocks
| Symbol | Company |
|---|---|
| `AAPL` | Apple |
| `MSFT` | Microsoft |
| `NVDA` | Nvidia |
| `AMZN` | Amazon |
| `SAP.DE` | SAP (Frankfurt exchange) |
| `VOW3.DE` | Volkswagen (Frankfurt exchange) |

*Tip: non-US stocks often need an exchange suffix, e.g. `.DE` (Germany), `.L` (London), `.PA` (Paris).*

### Commodities (Futures)
| Symbol | Commodity |
|---|---|
| `GC=F` | Gold |
| `SI=F` | Silver |
| `CL=F` | Crude Oil (WTI) |
| `BZ=F` | Crude Oil (Brent) |
| `NG=F` | Natural Gas |
| `HG=F` | Copper |
| `ZC=F` | Corn |
| `ZW=F` | Wheat |

### Cryptocurrency
| Symbol | Asset |
|---|---|
| `BTC-USD` | Bitcoin |
| `ETH-USD` | Ethereum |
| `SOL-USD` | Solana |

### ETFs
| Symbol | Fund |
|---|---|
| `SPY` | S&P 500 ETF |
| `QQQ` | Nasdaq 100 ETF |
| `GLD` | Gold ETF |
| `VWCE.DE` | Vanguard FTSE All-World (Xetra) |

### Example Comparisons Worth Trying

```
^GSPC, GC=F, BTC-USD              → S&P 500 vs. gold vs. Bitcoin, 2015–today
^GDAXI, GC=F                      → DAX vs. gold, EUR basis
CL=F, NG=F                        → Oil vs. natural gas through an energy crisis period
AAPL, MSFT, ^GSPC                 → Individual stocks vs. the broader index
SPY, GLD, BTC-USD                 → Classic "stocks vs. gold vs. crypto" comparison
```

## Notes

- Futures-based commodity tickers (`=F`) reflect front-month contract prices, not spot prices — there can be some divergence from spot due to roll costs over long periods, which is worth keeping in mind for multi-year comparisons.
- Inflation data is monthly and forward-filled to daily resolution for alignment with price data; this is a standard simplification, not a source of significant distortion for periods of a year or longer.
- The tool assumes the analyzed asset's price is already denominated in the currency matching the selected inflation basis (it does not perform currency conversion).
