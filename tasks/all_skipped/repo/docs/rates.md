# Shipping rates

All amounts are in cents, weights in grams (integers).

| zone     | base price (up to 500 g) | per extra 250 g block |
|----------|--------------------------|-----------------------|
| domestic | 500                      | 120                   |
| eu       | 1200                     | 300                   |
| intl     | 2500                     | 600                   |

- A parcel of 500 g or less pays the base price only.
- Above 500 g it pays the base price plus the per-block price for every started
  250 g block above 500 g (501 g is one block, 751 g is two).
- The maximum weight is 30000 g. A weight that is not a positive integer, a
  weight above the maximum, or an unknown zone raises `ValueError`.
