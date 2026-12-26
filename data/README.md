# Data

The price data are **not included** in this repository, because they belong to their providers. To run the code, obtain them yourself from a source whose terms allow it and save them here as `prices_12_bank_stocks_vn30.xlsx`.

| Item | Content |
|---|---|
| Series | Daily closing prices of 12 bank stocks and the VN30 index, 2020-01-02 to 2024-07-19 |
| Source used in the study | Public market data |
| Columns | `Date,EIB,VCB,VIB,VPB,TPB,TCB,STB,MBB,HDB,CTG,BID,ACB,VN30` |
| Format | Sheet `Giá`; keep only dates with a price for every series |

A later download can differ slightly from the data used in the study because providers revise and adjust their series. The published results are in `../reestimation/results/`.
