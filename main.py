"""
Real vs Nominal Returns Analyzer
=================================
Compares the nominal price performance of any stock, index, or commodity
against its inflation-adjusted ("real") performance over a user-defined
date range, in either USD or EUR terms.

Data sources:
    - Asset prices:  Yahoo Finance (via yfinance)
    - US inflation:  CPI-U, all items (FRED series CPIAUCSL)
    - EU inflation:  Euro area HICP, all items (FRED series CP0000EZ19M086NEST)
      (both pulled through pandas-datareader's free FRED interface, no API key needed)

Usage:
    python inflation_adjusted_returns.py
"""

import threading
from datetime import date, datetime

import customtkinter as ctk
import matplotlib.pyplot as plt
import pandas as pd
import yfinance as yf
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from pandas_datareader import data as pdr

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

CPI_SERIES = {
    "USD": ("CPIAUCSL", "US CPI-U (All Items)"),
    "EUR": ("CP0000EZ19M086NEST", "Euro Area HICP (All Items)"),
}

DEFAULT_TICKERS = "^GSPC, GC=F, BTC-USD"


class InflationAnalyzerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Real vs Nominal Returns Analyzer")
        self.geometry("1150x800")

        self.chart_frame = None
        self.canvas = None

        self._build_controls()
        self._build_output_area()

    # ------------------------------------------------------------------
    # UI construction
    # ------------------------------------------------------------------
    def _build_controls(self):
        panel = ctk.CTkFrame(self)
        panel.pack(fill="x", padx=20, pady=(20, 10))

        title = ctk.CTkLabel(
            panel, text="Real vs Nominal Returns Analyzer",
            font=("Arial", 22, "bold")
        )
        title.grid(row=0, column=0, columnspan=6, pady=(15, 5), padx=15, sticky="w")

        subtitle = ctk.CTkLabel(
            panel,
            text="Compare any assets against inflation over a custom date range.",
            font=("Arial", 12), text_color="gray70"
        )
        subtitle.grid(row=1, column=0, columnspan=6, pady=(0, 15), padx=15, sticky="w")

        # Tickers input
        ctk.CTkLabel(panel, text="Tickers (comma-separated):").grid(
            row=2, column=0, padx=(15, 5), pady=8, sticky="w")
        self.entry_tickers = ctk.CTkEntry(panel, width=350,
                                           placeholder_text="e.g. ^GSPC, GC=F, BTC-USD, AAPL")
        self.entry_tickers.insert(0, DEFAULT_TICKERS)
        self.entry_tickers.grid(row=2, column=1, columnspan=3, padx=5, pady=8, sticky="w")

        ctk.CTkLabel(panel, text="(Yahoo Finance symbols — stocks, indices, ETFs, "
                                  "commodities like GC=F/CL=F, or crypto like BTC-USD)",
                     font=("Arial", 10), text_color="gray60").grid(
            row=3, column=1, columnspan=4, padx=5, sticky="w")

        # Currency / inflation basis
        ctk.CTkLabel(panel, text="Inflation basis:").grid(
            row=2, column=4, padx=(20, 5), pady=8, sticky="w")
        self.currency_var = ctk.StringVar(value="USD")
        self.currency_menu = ctk.CTkOptionMenu(panel, values=["USD", "EUR"],
                                                variable=self.currency_var, width=100)
        self.currency_menu.grid(row=2, column=5, padx=5, pady=8, sticky="w")

        # Date range
        ctk.CTkLabel(panel, text="Start date (YYYY-MM-DD):").grid(
            row=4, column=0, padx=(15, 5), pady=8, sticky="w")
        self.entry_start = ctk.CTkEntry(panel, width=150)
        self.entry_start.insert(0, "2015-01-01")
        self.entry_start.grid(row=4, column=1, padx=5, pady=8, sticky="w")

        ctk.CTkLabel(panel, text="End date (YYYY-MM-DD):").grid(
            row=4, column=2, padx=(15, 5), pady=8, sticky="w")
        self.entry_end = ctk.CTkEntry(panel, width=150)
        self.entry_end.insert(0, date.today().isoformat())
        self.entry_end.grid(row=4, column=3, padx=5, pady=8, sticky="w")

        self.btn_run = ctk.CTkButton(panel, text="Run Analysis",
                                      command=self.run_analysis,
                                      fg_color="#2ecc71", hover_color="#27ae60",
                                      font=("Arial", 13, "bold"), width=140)
        self.btn_run.grid(row=4, column=5, padx=5, pady=8, sticky="e")

        self.status_label = ctk.CTkLabel(panel, text="Ready.", font=("Arial", 11),
                                          text_color="gray70")
        self.status_label.grid(row=5, column=0, columnspan=6, padx=15, pady=(0, 12), sticky="w")

    def _build_output_area(self):
        self.output_frame = ctk.CTkFrame(self)
        self.output_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.stats_box = ctk.CTkTextbox(self.output_frame, height=140, font=("Courier New", 12))
        self.stats_box.pack(fill="x", padx=10, pady=10)
        self.stats_box.configure(state="disabled")

        self.chart_container = ctk.CTkFrame(self.output_frame)
        self.chart_container.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    # ------------------------------------------------------------------
    # Actions
    # ------------------------------------------------------------------
    def run_analysis(self):
        self.btn_run.configure(state="disabled")
        self.status_label.configure(text="Fetching data...")
        threading.Thread(target=self._analyze, daemon=True).start()

    def _set_status(self, text):
        self.status_label.configure(text=text)

    def _analyze(self):
        try:
            tickers = [t.strip() for t in self.entry_tickers.get().split(",") if t.strip()]
            if not tickers:
                self._set_status("Please enter at least one ticker.")
                self.btn_run.configure(state="normal")
                return

            start = self.entry_start.get().strip()
            end = self.entry_end.get().strip()
            datetime.strptime(start, "%Y-%m-%d")
            datetime.strptime(end, "%Y-%m-%d")

            currency = self.currency_var.get()
            cpi_code, cpi_label = CPI_SERIES[currency]

            # --- Fetch inflation data ---
            self._set_status(f"Fetching {cpi_label}...")
            cpi = pdr.DataReader(cpi_code, "fred", start, end)
            cpi = cpi.rename(columns={cpi_code: "cpi"}).dropna()

            results = {}
            for ticker in tickers:
                self._set_status(f"Fetching prices for {ticker}...")
                prices = yf.download(ticker, start=start, end=end, progress=False,
                                      auto_adjust=True)
                if prices.empty:
                    continue
                close = prices["Close"]
                # yfinance sometimes returns a DataFrame (MultiIndex columns) even
                # for a single ticker -> squeeze it down to a plain Series.
                if isinstance(close, pd.DataFrame):
                    close = close.iloc[:, 0]
                close = close.dropna()
                results[ticker] = close

            if not results:
                self._set_status("No valid price data found for the given tickers/date range.")
                self.btn_run.configure(state="normal")
                return

            self._set_status("Calculating real vs nominal returns...")
            self._render_results(results, cpi, cpi_label, currency, start, end)
            self._set_status("Done.")

        except ValueError:
            self._set_status("Invalid date format. Use YYYY-MM-DD.")
        except Exception as e:
            self._set_status(f"Error: {e}")
        finally:
            self.btn_run.configure(state="normal")

    # ------------------------------------------------------------------
    # Calculation + rendering
    # ------------------------------------------------------------------
    def _render_results(self, results, cpi, cpi_label, currency, start, end):
        # Monthly CPI -> daily forward-filled series aligned to each asset's dates
        cpi_daily = cpi["cpi"].resample("D").ffill()

        stats_lines = []
        stats_lines.append(f"Period: {start} to {end}   |   Inflation basis: {cpi_label} ({currency})\n")
        stats_lines.append(f"{'Ticker':<12}{'Nominal Return':>18}{'Real Return':>16}{'Inflation (period)':>20}")
        stats_lines.append("-" * 66)

        series_to_plot = {}

        for ticker, close in results.items():
            aligned_cpi = cpi_daily.reindex(close.index, method="ffill")
            valid = aligned_cpi.notna()
            close_v = close[valid]
            cpi_v = aligned_cpi[valid]
            if len(close_v) < 2:
                continue

            nominal_return = close_v.iloc[-1] / close_v.iloc[0] - 1

            # Deflate prices to first-period purchasing power, then compute real return
            real_price = close_v * (cpi_v.iloc[0] / cpi_v)
            real_return = real_price.iloc[-1] / real_price.iloc[0] - 1

            inflation_total = cpi_v.iloc[-1] / cpi_v.iloc[0] - 1

            stats_lines.append(
                f"{ticker:<12}{nominal_return:>17.1%} {real_return:>15.1%} {inflation_total:>19.1%}"
            )

            series_to_plot[ticker] = {
                "nominal": (close_v / close_v.iloc[0]) * 100,
                "real": (real_price / real_price.iloc[0]) * 100,
            }

        self.stats_box.configure(state="normal")
        self.stats_box.delete("1.0", "end")
        self.stats_box.insert("1.0", "\n".join(stats_lines))
        self.stats_box.configure(state="disabled")

        self._plot(series_to_plot, currency)

    def _plot(self, series_to_plot, currency):
        for widget in self.chart_container.winfo_children():
            widget.destroy()

        fig, axes = plt.subplots(1, 2, figsize=(11, 4.8))
        colors = ["#3498db", "#e67e22", "#2ecc71", "#e74c3c", "#9b59b6", "#1abc9c"]

        ax_nom, ax_real = axes
        for i, (ticker, s) in enumerate(series_to_plot.items()):
            color = colors[i % len(colors)]
            ax_nom.plot(s["nominal"], label=ticker, color=color, lw=1.6)
            ax_real.plot(s["real"], label=ticker, color=color, lw=1.6)

        ax_nom.set_title("Nominal Performance (indexed to 100)")
        ax_nom.axhline(100, color="gray", lw=0.8, ls="--")
        ax_nom.legend(fontsize=8)
        ax_nom.grid(alpha=0.25)

        ax_real.set_title(f"Real Performance, inflation-adjusted ({currency}, indexed to 100)")
        ax_real.axhline(100, color="gray", lw=0.8, ls="--")
        ax_real.legend(fontsize=8)
        ax_real.grid(alpha=0.25)

        fig.tight_layout()

        self.canvas = FigureCanvasTkAgg(fig, master=self.chart_container)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)


if __name__ == "__main__":
    app = InflationAnalyzerApp()
    app.mainloop()
