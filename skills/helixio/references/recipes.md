# Core recipes

This snapshot uses a bare market at the synthetic example date. Query again
for the requested valuation date and compare with source-specific recipes.
A key groups curves. The role selects the segment of the curve and its
template tells you which conventions to use. Inspect each window before
combining policy meetings, futures and swaps. A blank window leaves the
segment unrestricted by this column.

```python
import helixio as hlx

catalog = hlx.MarketContext("2026-11-02").recipes().to_dict()
keys = sorted(set(catalog["key"]))
assert "USD" in keys and "ZAR" in keys
print(keys)
```

| Key | Curve | Role | Template | Window |
|---|---|---|---|---|
| AUD | discount | swaps | AUD-AONIA-OIS |  |
| AUD | projection(AONIA) | telescoping |  |  |
| BRL-CSA-USD | discount | ndf | BRL-USD-NDF |  |
| CAD | discount | swaps | CAD-CORRA-OIS |  |
| CAD | projection(CORRA) | telescoping |  |  |
| CHF | discount | swaps | CHF-SARON-OIS |  |
| CHF | projection(SARON) | telescoping |  |  |
| CLP-CSA-USD | discount | ndf | CLP-USD-NDF |  |
| CNY-CSA-USD | discount | ndf | CNY-USD-NDF |  |
| COP-CSA-USD | discount | ndf | COP-USD-NDF |  |
| CZK | discount | swaps | CZK-PRIBOR-6M-IRS |  |
| CZK | projection(CZK-PRIBOR-6M) | telescoping |  |  |
| DKK | discount | swaps | DKK-DESTR-OIS |  |
| DKK | projection(DESTR) | telescoping |  |  |
| EUR | discount | deposit | EUR-ESTR-DEPO |  |
| EUR | discount | futures | EUR-ESTR-3M-FUT |  |
| EUR | discount | policy | EUR-ESTR-MeetingOIS |  |
| EUR | discount | swaps | EUR-ESTR-OIS |  |
| EUR | projection(ESTR) | telescoping |  |  |
| EUR | projection(EURIBOR) | own_strip | EUR-EURIBOR-3M-IRS |  |
| EUR-CSA-USD | discount | basis | EUR-USD-ESTR-SOFR-BASIS |  |
| EUR-CSA-USD | discount | fx_swaps | EUR-USD-FXSWAP |  |
| GBP | discount | deposit | GBP-SONIA-DEPO |  |
| GBP | discount | futures | GBP-SONIA-3M-FUT |  |
| GBP | discount | policy | GBP-SONIA-MeetingOIS |  |
| GBP | discount | swaps | GBP-SONIA-OIS |  |
| GBP | projection(SONIA) | telescoping |  |  |
| HKD | discount | swaps | HKD-HONIA-OIS |  |
| HKD | projection(HONIA) | telescoping |  |  |
| HUF | discount | swaps | HUF-BUBOR-6M-IRS |  |
| HUF | projection(HUF-BUBOR-6M) | telescoping |  |  |
| IDR-CSA-USD | discount | ndf | IDR-USD-NDF |  |
| ILS | discount | swaps | ILS-SHIR-OIS |  |
| ILS | projection(SHIR) | telescoping |  |  |
| INR | discount | swaps | INR-MIBOR-OIS |  |
| INR | projection(MIBOR) | telescoping |  |  |
| INR-CSA-USD | discount | ndf | INR-USD-NDF |  |
| JPY | discount | swaps | JPY-TONA-OIS |  |
| JPY | projection(TONA) | telescoping |  |  |
| KRW | discount | swaps | KRW-KOFR-OIS |  |
| KRW | projection(KOFR) | telescoping |  |  |
| KRW | projection(KRW-CD-3M) | own_strip | KRW-CD-NDS |  |
| KRW-CSA-USD | discount | ndf | KRW-USD-NDF |  |
| MXN | discount | swaps | MXN-F-TIIE-OIS |  |
| MXN | projection(F-TIIE) | telescoping |  |  |
| MYR-CSA-USD | discount | ndf | MYR-USD-NDF |  |
| NOK | discount | swaps | NOK-NOWA-OIS |  |
| NOK | projection(NOWA) | telescoping |  |  |
| NZD | discount | swaps | NZD-NZIONA-OIS |  |
| NZD | projection(NZIONA) | telescoping |  |  |
| PHP-CSA-USD | discount | ndf | PHP-USD-NDF |  |
| PLN | discount | swaps | PLN-POLSTR-OIS |  |
| PLN | projection(POLSTR) | telescoping |  |  |
| PLN | projection(WIBOR) | own_strip | PLN-WIBOR-3M-IRS |  |
| RON-CSA-EUR | discount | fixed_float_xccy | RON-EUR-CCS |  |
| SEK | discount | swaps | SEK-SWESTR-OIS |  |
| SEK | projection(SWESTR) | telescoping |  |  |
| SGD | discount | swaps | SGD-SORA-OIS |  |
| SGD | projection(SORA) | telescoping |  |  |
| THB | discount | swaps | THB-THOR-OIS |  |
| THB | projection(THOR) | telescoping |  |  |
| TRY | discount | swaps | TRY-TLREF-OIS |  |
| TRY | projection(TLREF) | telescoping |  |  |
| TRY-CSA-USD | discount | fixed_float_xccy | TRY-USD-CCS |  |
| TWD-CSA-USD | discount | ndf | TWD-USD-NDF |  |
| USD | discount | deposit | USD-SOFR-DEPO |  |
| USD | discount | futures | USD-SOFR-3M-FUT |  |
| USD | discount | policy | USD-SOFR-MeetingOIS |  |
| USD | discount | swaps | USD-SOFR-OIS |  |
| USD | projection(SOFR) | telescoping |  |  |
| USD-CSA-EUR | discount | triangulated | USD |  |
| ZAR | discount | swaps | ZAR-ZARONIA-OIS |  |
| ZAR | projection(ZARONIA) | telescoping |  |  |
