"""How firmly a municipality's mean price is established, and where to say so.

Every price in this panel is the arithmetic mean of that year's small-house
sales in that municipality. SCB publishes the count behind it (BO0501C1) in
the same table as the price, so the two always agree about which sales they
describe, and the count is what turns a price from a number into a number
with a margin.

**Why 30.** Removing each year's national move, so that what is left is a
municipality's own wobble rather than the market's, the standard deviation of
the annual price change falls with the count almost exactly as 1/sqrt(n):

    sales/year   <20    20-25   25-30   30-50   50-100   100-200   200+
    wobble       17.4%  15.3%   18.2%   14.2%   10.3%    7.0%      4.3%

That shape is the signature of sampling noise, not of local volatility: a
place where houses genuinely swung 17 % a year would not calm down merely by
selling more of them. Below 30 the wobble is roughly double the panel's
typical, which puts the standard error of the level near 12 %, enough to move
a municipality across a risk-class boundary on sampling alone.

Thirty is the conservative line. Fifty is where the wobble first drops to
about 10 % and would be the defensible alternative, but it marks 11 % of
municipality-years against 3.7 %, and a flag on one year in nine stops being
read. Under the line sit 117 of 3 190 municipality-years and 17 municipalities
in the index period, all of them sparsely populated.

**What it is not.** The count is not a weight. The index compares
municipalities with each other, and weighting by sales would quietly convert
it into a national aggregate in which Stockholm counted for sixty Dorotea.
Nor is a flagged value wrong: it is a mean of few observations, which is a
statement about its precision and not about its correctness.
"""

from __future__ import annotations

import pandas as pd

#: Below this many sales in the year, say so wherever the price is shown.
MIN_SALES = 30

#: What the panel calls the count, so no page spells the column itself.
SALES_COLUMN = "n_sales"


def is_thin(n_sales: object) -> bool:
    """Whether one price rests on too few sales to be read at face value.

    A missing count is not thin. It means the price was inherited from the
    county, which `has_native_price` already records and which the pages say
    in their own words; claiming it is thinly evidenced would be a second,
    different and wrong caveat.
    """
    if n_sales is None or pd.isna(n_sales):
        return False
    return float(n_sales) < MIN_SALES


def thin_mask(frame: pd.DataFrame) -> pd.Series:
    """The rows of a panel whose price rests on fewer than `MIN_SALES` sales."""
    if SALES_COLUMN not in frame.columns:
        return pd.Series(False, index=frame.index)
    counts = pd.to_numeric(frame[SALES_COLUMN], errors="coerce")
    return counts.notna() & (counts < MIN_SALES)
