# Gap Direction — Short ATM NIFTY Weekly (heads-tails with the coin replaced)

## Strategy

- 09:30: sell one ATM weekly option, chosen by the opening gap:
  - gap up, held above prev close → **sell PE**; gap up, broke back to prev close → **sell CE**
  - gap down, held below prev close → **sell CE**; gap down, broke back to prev close → **sell PE**
- `touch` rule: the gap is broken if any 5m bar 09:15–09:25 reached prev close
- `close` rule: the gap is broken if the 09:25 bar (closes 09:30) finished past prev close
- Stop at +SL% of premium; stopped before 12:00 → sell the opposite option at 12:00, same SL
- No target, exit 15:20. Brokerage Rs 25/order, slippage 0.5 pt/order — identical to heads-tails
- Period 2020-01-01 → 2026-06-16, capital Rs 500,000, qty ~300
- **Inverse** = the opposite choice on every day. **Random** = mean of 5 coin-flip seeds on the same days.

## Results

| Rule | Min gap | SL | Days | Net P/L | CAGR | Max DD | Lowest equity | Win% | Inverse net | Random avg net | Random avg DD | Beats random seeds |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| touch | 0 | 20% | 1572 | Rs 382,122 | 9.19% | Rs 405,192 | Rs 427,893 | 43.6% | Rs 1,205,601 | Rs 885,409 | Rs 309,110 | 0/5 |
| touch | 0 | 30% | 1572 | Rs 720,841 | 14.83% | Rs 407,541 | Rs 494,760 | 47.3% | Rs 1,020,067 | Rs 1,094,570 | Rs 320,630 | 1/5 |
| touch | 0 | 40% | 1572 | Rs 562,660 | 12.39% | Rs 446,274 | Rs 497,158 | 49.7% | Rs 1,178,278 | Rs 1,195,242 | Rs 378,197 | 0/5 |
| touch | 0 | 50% | 1572 | Rs 172,580 | 4.70% | Rs 523,856 | Rs 496,368 | 51.3% | Rs 1,193,903 | Rs 1,147,446 | Rs 413,169 | 0/5 |
| touch | 25 | 20% | 1179 | −Rs 7,226 | -0.23% | Rs 525,274 | Rs 409,639 | 42.8% | Rs 1,293,603 | Rs 514,698 | Rs 346,085 | 0/5 |
| touch | 25 | 30% | 1179 | Rs 149,599 | 4.15% | Rs 590,995 | Rs 500,000 | 46.9% | Rs 1,004,493 | Rs 488,396 | Rs 498,250 | 1/5 |
| touch | 25 | 40% | 1179 | Rs 252,508 | 6.55% | Rs 536,657 | Rs 500,000 | 50.2% | Rs 1,238,218 | Rs 635,524 | Rs 464,449 | 1/5 |
| touch | 25 | 50% | 1179 | −Rs 173,677 | -6.41% | Rs 749,842 | Rs 279,758 | 51.7% | Rs 971,238 | Rs 292,482 | Rs 681,614 | 1/5 |
| touch | 50 | 20% | 852 | −Rs 136,196 | -4.82% | Rs 435,248 | Rs 344,607 | 42.6% | Rs 921,583 | Rs 207,450 | Rs 355,912 | 1/5 |
| touch | 50 | 30% | 852 | Rs 53,755 | 1.60% | Rs 410,610 | Rs 425,361 | 46.8% | Rs 847,254 | Rs 280,050 | Rs 391,170 | 1/5 |
| touch | 50 | 40% | 852 | Rs 73,190 | 2.14% | Rs 452,475 | Rs 462,670 | 49.8% | Rs 871,520 | Rs 285,636 | Rs 437,994 | 2/5 |
| touch | 50 | 50% | 852 | −Rs 181,552 | -6.76% | Rs 633,284 | Rs 277,274 | 50.9% | Rs 589,533 | Rs 30,612 | Rs 610,781 | 2/5 |
| close | 0 | 20% | 1572 | Rs 230,097 | 6.04% | Rs 385,840 | Rs 406,940 | 43.1% | Rs 1,357,626 | Rs 885,409 | Rs 309,110 | 0/5 |
| close | 0 | 30% | 1572 | Rs 747,090 | 15.21% | Rs 265,365 | Rs 475,224 | 47.4% | Rs 993,818 | Rs 1,094,570 | Rs 320,630 | 1/5 |
| close | 0 | 40% | 1572 | Rs 882,564 | 17.06% | Rs 467,291 | Rs 496,692 | 50.5% | Rs 858,373 | Rs 1,195,242 | Rs 378,197 | 0/5 |
| close | 0 | 50% | 1572 | Rs 901,918 | 17.32% | Rs 588,558 | Rs 478,035 | 53.0% | Rs 464,565 | Rs 1,147,446 | Rs 413,169 | 1/5 |
| close | 25 | 20% | 1179 | Rs 59,513 | 1.76% | Rs 385,235 | Rs 395,682 | 43.3% | Rs 1,226,864 | Rs 514,698 | Rs 346,085 | 0/5 |
| close | 25 | 30% | 1179 | Rs 243,234 | 6.35% | Rs 305,457 | Rs 433,306 | 47.1% | Rs 910,857 | Rs 488,396 | Rs 498,250 | 1/5 |
| close | 25 | 40% | 1179 | Rs 457,756 | 10.62% | Rs 317,648 | Rs 462,202 | 50.5% | Rs 1,032,970 | Rs 635,524 | Rs 464,449 | 1/5 |
| close | 25 | 50% | 1179 | Rs 141,008 | 3.93% | Rs 511,065 | Rs 438,842 | 52.1% | Rs 656,553 | Rs 292,482 | Rs 681,614 | 1/5 |
| close | 50 | 20% | 852 | Rs 41,693 | 1.25% | Rs 360,756 | Rs 409,597 | 43.4% | Rs 743,694 | Rs 207,450 | Rs 355,912 | 2/5 |
| close | 50 | 30% | 852 | Rs 247,876 | 6.45% | Rs 286,334 | Rs 387,516 | 47.1% | Rs 653,132 | Rs 280,050 | Rs 391,170 | 3/5 |
| close | 50 | 40% | 852 | Rs 160,153 | 4.41% | Rs 371,848 | Rs 462,670 | 49.4% | Rs 784,558 | Rs 285,636 | Rs 437,994 | 3/5 |
| close | 50 | 50% | 852 | −Rs 8,188 | -0.26% | Rs 439,125 | Rs 445,568 | 50.8% | Rs 416,168 | Rs 30,612 | Rs 610,781 | 3/5 |

## P/L by gap scenario

| Rule | Min gap | SL | Scenario | Days | Net P/L | Avg/day | Win% |
|---|---:|---:|---|---:|---:|---:|---:|
| touch | 0 | 20% | up_held | 664 | −Rs 183,009 | −Rs 276 | 42.8% |
| touch | 0 | 20% | down_held | 354 | Rs 6,093 | Rs 17 | 42.1% |
| touch | 0 | 20% | up_broke | 337 | Rs 170,526 | Rs 506 | 43.3% |
| touch | 0 | 20% | down_broke | 217 | Rs 388,512 | Rs 1,790 | 49.3% |
| touch | 0 | 30% | up_held | 664 | Rs 48,866 | Rs 74 | 47.7% |
| touch | 0 | 30% | down_held | 354 | Rs 130,504 | Rs 369 | 44.9% |
| touch | 0 | 30% | up_broke | 337 | Rs 164,620 | Rs 488 | 46.0% |
| touch | 0 | 30% | down_broke | 217 | Rs 376,851 | Rs 1,737 | 51.6% |
| touch | 0 | 40% | up_held | 664 | −Rs 58,680 | −Rs 88 | 50.6% |
| touch | 0 | 40% | down_held | 354 | Rs 174,316 | Rs 492 | 48.0% |
| touch | 0 | 40% | up_broke | 337 | Rs 142,194 | Rs 422 | 48.7% |
| touch | 0 | 40% | down_broke | 217 | Rs 304,831 | Rs 1,405 | 51.2% |
| touch | 0 | 50% | up_held | 664 | −Rs 162,998 | −Rs 245 | 53.2% |
| touch | 0 | 50% | down_held | 354 | −Rs 99,929 | −Rs 282 | 48.6% |
| touch | 0 | 50% | up_broke | 337 | Rs 264,654 | Rs 785 | 51.9% |
| touch | 0 | 50% | down_broke | 217 | Rs 170,853 | Rs 787 | 49.3% |
| touch | 25 | 20% | down_held | 319 | Rs 62,376 | Rs 196 | 42.9% |
| touch | 25 | 20% | up_held | 617 | −Rs 194,053 | −Rs 315 | 42.5% |
| touch | 25 | 20% | down_broke | 80 | Rs 46,477 | Rs 581 | 48.8% |
| touch | 25 | 20% | up_broke | 163 | Rs 77,974 | Rs 478 | 41.1% |
| touch | 25 | 30% | down_held | 319 | Rs 210,171 | Rs 659 | 46.4% |
| touch | 25 | 30% | up_held | 617 | −Rs 70,438 | −Rs 114 | 47.2% |
| touch | 25 | 30% | down_broke | 80 | −Rs 56,722 | −Rs 709 | 47.5% |
| touch | 25 | 30% | up_broke | 163 | Rs 66,588 | Rs 409 | 46.6% |
| touch | 25 | 40% | down_held | 319 | Rs 300,018 | Rs 940 | 49.8% |
| touch | 25 | 40% | up_held | 617 | −Rs 103,059 | −Rs 167 | 50.4% |
| touch | 25 | 40% | down_broke | 80 | −Rs 56,264 | −Rs 703 | 48.8% |
| touch | 25 | 40% | up_broke | 163 | Rs 111,814 | Rs 686 | 50.9% |
| touch | 25 | 50% | down_held | 319 | Rs 14,761 | Rs 46 | 49.8% |
| touch | 25 | 50% | up_held | 617 | −Rs 192,283 | −Rs 312 | 53.0% |
| touch | 25 | 50% | down_broke | 80 | −Rs 201,063 | −Rs 2,513 | 46.2% |
| touch | 25 | 50% | up_broke | 163 | Rs 204,908 | Rs 1,257 | 53.4% |
| touch | 50 | 20% | down_held | 250 | Rs 131,575 | Rs 526 | 44.4% |
| touch | 50 | 20% | up_held | 497 | −Rs 160,750 | −Rs 323 | 42.7% |
| touch | 50 | 20% | down_broke | 38 | Rs 16,656 | Rs 438 | 42.1% |
| touch | 50 | 20% | up_broke | 67 | −Rs 123,677 | −Rs 1,846 | 35.8% |
| touch | 50 | 30% | down_held | 250 | Rs 312,547 | Rs 1,250 | 47.2% |
| touch | 50 | 30% | up_held | 497 | −Rs 80,423 | −Rs 162 | 47.5% |
| touch | 50 | 30% | down_broke | 38 | −Rs 41,982 | −Rs 1,105 | 47.4% |
| touch | 50 | 30% | up_broke | 67 | −Rs 136,388 | −Rs 2,036 | 40.3% |
| touch | 50 | 40% | down_held | 250 | Rs 443,036 | Rs 1,772 | 50.8% |
| touch | 50 | 40% | up_held | 497 | −Rs 216,604 | −Rs 436 | 50.1% |
| touch | 50 | 40% | down_broke | 38 | −Rs 42,859 | −Rs 1,128 | 47.4% |
| touch | 50 | 40% | up_broke | 67 | −Rs 110,382 | −Rs 1,647 | 44.8% |
| touch | 50 | 50% | down_held | 250 | Rs 248,729 | Rs 995 | 50.4% |
| touch | 50 | 50% | up_held | 497 | −Rs 246,582 | −Rs 496 | 52.5% |
| touch | 50 | 50% | down_broke | 38 | −Rs 142,781 | −Rs 3,757 | 42.1% |
| touch | 50 | 50% | up_broke | 67 | −Rs 40,918 | −Rs 611 | 46.3% |
| close | 0 | 20% | up_held | 829 | −Rs 114,787 | −Rs 138 | 42.9% |
| close | 0 | 20% | down_held | 465 | Rs 13,216 | Rs 28 | 41.7% |
| close | 0 | 20% | up_broke | 172 | −Rs 55,436 | −Rs 322 | 41.9% |
| close | 0 | 20% | down_broke | 106 | Rs 387,104 | Rs 3,652 | 52.8% |
| close | 0 | 30% | up_held | 829 | Rs 218,559 | Rs 264 | 48.1% |
| close | 0 | 30% | down_held | 465 | Rs 136,735 | Rs 294 | 44.3% |
| close | 0 | 30% | up_broke | 172 | −Rs 48,946 | −Rs 285 | 45.3% |
| close | 0 | 30% | down_broke | 106 | Rs 440,741 | Rs 4,158 | 58.5% |
| close | 0 | 40% | up_held | 829 | Rs 265,209 | Rs 320 | 51.5% |
| close | 0 | 40% | down_held | 465 | Rs 254,153 | Rs 547 | 48.4% |
| close | 0 | 40% | up_broke | 172 | −Rs 12,830 | −Rs 75 | 47.7% |
| close | 0 | 40% | down_broke | 106 | Rs 376,032 | Rs 3,547 | 56.6% |
| close | 0 | 50% | up_held | 829 | Rs 158,958 | Rs 192 | 53.9% |
| close | 0 | 50% | down_held | 465 | Rs 167,222 | Rs 360 | 50.3% |
| close | 0 | 50% | up_broke | 172 | Rs 223,659 | Rs 1,300 | 53.5% |
| close | 0 | 50% | down_broke | 106 | Rs 352,079 | Rs 3,322 | 56.6% |
| close | 25 | 20% | down_held | 362 | Rs 90,988 | Rs 251 | 43.4% |
| close | 25 | 20% | up_held | 704 | −Rs 141,284 | −Rs 201 | 42.8% |
| close | 25 | 20% | down_broke | 37 | Rs 124,100 | Rs 3,354 | 54.1% |
| close | 25 | 20% | up_broke | 76 | −Rs 14,291 | −Rs 188 | 43.4% |
| close | 25 | 30% | down_held | 362 | Rs 206,131 | Rs 569 | 45.9% |
| close | 25 | 30% | up_held | 704 | −Rs 41,655 | −Rs 59 | 47.0% |
| close | 25 | 30% | down_broke | 37 | Rs 101,250 | Rs 2,736 | 56.8% |
| close | 25 | 30% | up_broke | 76 | −Rs 22,492 | −Rs 296 | 48.7% |
| close | 25 | 40% | down_held | 362 | Rs 293,737 | Rs 811 | 49.4% |
| close | 25 | 40% | up_held | 704 | Rs 107,869 | Rs 153 | 50.9% |
| close | 25 | 40% | down_broke | 37 | Rs 43,064 | Rs 1,164 | 51.4% |
| close | 25 | 40% | up_broke | 76 | Rs 13,086 | Rs 172 | 51.3% |
| close | 25 | 50% | down_held | 362 | Rs 82,040 | Rs 227 | 50.3% |
| close | 25 | 50% | up_held | 704 | −Rs 63,651 | −Rs 90 | 53.0% |
| close | 25 | 50% | down_broke | 37 | −Rs 33,141 | −Rs 896 | 45.9% |
| close | 25 | 50% | up_broke | 76 | Rs 155,760 | Rs 2,049 | 55.3% |
| close | 50 | 20% | down_held | 273 | Rs 96,637 | Rs 354 | 44.0% |
| close | 50 | 20% | up_held | 531 | −Rs 48,096 | −Rs 91 | 43.3% |
| close | 50 | 20% | down_broke | 15 | Rs 77,452 | Rs 5,163 | 46.7% |
| close | 50 | 20% | up_broke | 33 | −Rs 84,300 | −Rs 2,555 | 39.4% |
| close | 50 | 30% | down_held | 273 | Rs 313,643 | Rs 1,149 | 46.9% |
| close | 50 | 30% | up_held | 531 | Rs 36,081 | Rs 68 | 47.6% |
| close | 50 | 30% | down_broke | 15 | Rs 37,955 | Rs 2,530 | 46.7% |
| close | 50 | 30% | up_broke | 33 | −Rs 139,802 | −Rs 4,236 | 39.4% |
| close | 50 | 40% | down_held | 273 | Rs 408,918 | Rs 1,498 | 50.2% |
| close | 50 | 40% | up_held | 531 | −Rs 90,958 | −Rs 171 | 50.1% |
| close | 50 | 40% | down_broke | 15 | −Rs 16,936 | −Rs 1,129 | 33.3% |
| close | 50 | 40% | up_broke | 33 | −Rs 140,871 | −Rs 4,269 | 39.4% |
| close | 50 | 50% | down_held | 273 | Rs 242,365 | Rs 888 | 50.2% |
| close | 50 | 50% | up_held | 531 | −Rs 176,848 | −Rs 333 | 52.2% |
| close | 50 | 50% | down_broke | 15 | −Rs 70,534 | −Rs 4,702 | 26.7% |
| close | 50 | 50% | up_broke | 33 | −Rs 3,171 | −Rs 96 | 45.5% |
