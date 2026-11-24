# Gap Fade — Walk-Forward (inverse of the gap-direction rule)

Inverse rule: gap up held → **sell CE**; gap up broke → **sell PE**; gap down held → **sell PE**; gap down broke → **sell CE**. Trade mechanics identical to heads-tails (09:30 ATM short, % SL, noon reverse, exit 15:20, Rs 25/order, 0.5 pt slippage/order, Rs 5L capital).

- In-sample: 2020-01-01 → 2023-12-31. Out-of-sample: 2024-01-01 → end of data.
- Selection: highest in-sample Net P/L ÷ Max DD across all 24 combos, chosen before looking at OOS.
- Caveat: the *idea* of inverting came from the full 2020–2026 run, so OOS is not fully blind.

## Selected combo

**close rule, min gap 0 pts, SL 20%**

| Period | Days | Net P/L | CAGR | Max DD | Lowest equity | Win% | Random avg net | Original rule net | Beats random seeds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| In-sample | 985 | Rs 1,134,322 | 34.54% | Rs 139,526 | Rs 443,258 | 45.8% | Rs 673,630 | — | — |
| Out-of-sample | 587 | Rs 223,304 | 16.22% | Rs 346,724 | Rs 500,000 | 42.2% | Rs 211,779 | −Rs 82,238 | 3/5 |
| Full period | 1572 | Rs 1,357,626 | 22.54% | Rs 346,724 | Rs 443,258 | 44.5% | — | — | — |

### Year by year (selected combo)

| Year | Gap fade | Random avg | Random min | Random max |
|---|---:|---:|---:|---:|
| 2020 | Rs 221,384 | Rs 113,411 | −Rs 31,052 | Rs 314,219 |
| 2021 | Rs 372,585 | Rs 138,784 | −Rs 4,893 | Rs 275,968 |
| 2022 | Rs 570,168 | Rs 405,612 | Rs 150,710 | Rs 509,494 |
| 2023 | −Rs 29,815 | Rs 15,823 | −Rs 81,125 | Rs 53,144 |
| 2024 | Rs 278,244 | Rs 159,828 | Rs 5,189 | Rs 335,922 |
| 2025 | −Rs 151,758 | −Rs 19,420 | −Rs 287,191 | Rs 119,688 |
| 2026 | Rs 96,818 | Rs 71,371 | −Rs 57,787 | Rs 243,265 |

## Every combo, out-of-sample

| Rule | Min gap | SL | IS net | IS DD | IS score | OOS net | OOS CAGR | OOS DD | OOS random avg | OOS random DD | OOS original rule | Beats random |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| close | 0 | 20% | Rs 1,134,322 | Rs 139,526 | 8.13 | Rs 223,304 | 16.22% | Rs 346,724 | Rs 211,779 | Rs 303,313 | −Rs 82,238 | 3/5 |
| close | 25 | 40% | Rs 1,188,394 | Rs 167,932 | 7.08 | −Rs 155,424 | -14.08% | Rs 415,234 | −Rs 103,711 | Rs 437,505 | Rs 241,232 | 1/5 |
| close | 0 | 30% | Rs 1,158,833 | Rs 174,700 | 6.63 | −Rs 165,015 | -15.05% | Rs 560,936 | Rs 351,057 | Rs 309,540 | Rs 443,424 | 0/5 |
| close | 25 | 20% | Rs 948,739 | Rs 145,145 | 6.54 | Rs 278,125 | 19.76% | Rs 316,295 | Rs 13,561 | Rs 346,085 | −Rs 150,229 | 5/5 |
| close | 25 | 30% | Rs 1,084,357 | Rs 176,060 | 6.16 | −Rs 173,500 | -15.95% | Rs 508,764 | −Rs 166,645 | Rs 463,529 | Rs 58,899 | 3/5 |
| touch | 25 | 20% | Rs 888,244 | Rs 149,233 | 5.95 | Rs 405,359 | 27.38% | Rs 177,380 | Rs 13,561 | Rs 346,085 | −Rs 277,463 | 5/5 |
| touch | 0 | 20% | Rs 1,092,526 | Rs 193,882 | 5.64 | Rs 113,075 | 8.66% | Rs 302,520 | Rs 211,779 | Rs 303,313 | Rs 27,991 | 1/5 |
| touch | 25 | 40% | Rs 963,443 | Rs 178,991 | 5.38 | Rs 274,775 | 19.55% | Rs 312,958 | −Rs 103,711 | Rs 437,505 | −Rs 188,967 | 5/5 |
| close | 0 | 40% | Rs 1,195,291 | Rs 224,382 | 5.33 | −Rs 336,918 | -36.63% | Rs 698,134 | Rs 333,811 | Rs 361,560 | Rs 634,712 | 0/5 |
| close | 50 | 40% | Rs 776,985 | Rs 162,674 | 4.78 | Rs 7,573 | 0.61% | Rs 239,029 | −Rs 56,911 | Rs 386,479 | Rs 3,779 | 3/5 |
| touch | 25 | 30% | Rs 878,339 | Rs 188,675 | 4.66 | Rs 126,154 | 9.61% | Rs 216,232 | −Rs 166,645 | Rs 463,529 | −Rs 240,755 | 5/5 |
| touch | 0 | 40% | Rs 1,040,516 | Rs 243,988 | 4.26 | Rs 137,762 | 10.42% | Rs 232,223 | Rs 333,811 | Rs 361,560 | Rs 160,033 | 1/5 |
| close | 50 | 30% | Rs 715,411 | Rs 169,048 | 4.23 | −Rs 62,279 | -5.28% | Rs 359,656 | −Rs 16,376 | Rs 339,901 | Rs 144,586 | 2/5 |
| close | 25 | 50% | Rs 946,750 | Rs 228,315 | 4.15 | −Rs 290,197 | -29.81% | Rs 640,501 | −Rs 323,636 | Rs 635,611 | Rs 74,655 | 3/5 |
| touch | 50 | 40% | Rs 678,809 | Rs 165,698 | 4.10 | Rs 192,711 | 14.21% | Rs 178,385 | −Rs 56,911 | Rs 386,479 | −Rs 181,360 | 4/5 |
| touch | 0 | 30% | Rs 1,025,213 | Rs 265,643 | 3.86 | −Rs 5,146 | -0.42% | Rs 389,511 | Rs 351,057 | Rs 309,540 | Rs 283,556 | 1/5 |
| touch | 0 | 50% | Rs 1,083,270 | Rs 284,422 | 3.81 | Rs 110,633 | 8.48% | Rs 336,604 | Rs 309,545 | Rs 380,033 | −Rs 32,825 | 1/5 |
| close | 50 | 20% | Rs 527,709 | Rs 139,372 | 3.79 | Rs 215,985 | 15.76% | Rs 230,647 | −Rs 42,975 | Rs 350,626 | −Rs 104,036 | 4/5 |
| touch | 50 | 30% | Rs 635,107 | Rs 170,300 | 3.73 | Rs 212,147 | 15.51% | Rs 215,435 | −Rs 16,376 | Rs 339,901 | −Rs 129,839 | 5/5 |
| touch | 25 | 50% | Rs 807,895 | Rs 227,218 | 3.56 | Rs 163,343 | 12.21% | Rs 304,605 | −Rs 323,636 | Rs 635,611 | −Rs 378,884 | 5/5 |
| close | 0 | 50% | Rs 1,002,935 | Rs 287,032 | 3.49 | −Rs 538,370 | -100.00% | Rs 943,860 | Rs 309,545 | Rs 380,033 | Rs 616,178 | 0/5 |
| touch | 50 | 20% | Rs 530,615 | Rs 158,286 | 3.35 | Rs 390,968 | 26.55% | Rs 201,389 | −Rs 42,975 | Rs 350,626 | −Rs 279,019 | 5/5 |
| close | 50 | 50% | Rs 585,330 | Rs 221,808 | 2.64 | −Rs 169,161 | -15.49% | Rs 491,991 | −Rs 136,342 | Rs 504,534 | −Rs 71,316 | 3/5 |
| touch | 50 | 50% | Rs 519,922 | Rs 225,683 | 2.30 | Rs 69,610 | 5.46% | Rs 283,961 | −Rs 136,342 | Rs 504,534 | −Rs 310,087 | 3/5 |
