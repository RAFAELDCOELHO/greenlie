# receipt

Plain-text receipts for the shop's order emails.

```python
from receipt import render
print(render([("Widget", 2, "5.00")], discount_pct=10, tax_pct=8))
```

Run the tests with `pytest`.
