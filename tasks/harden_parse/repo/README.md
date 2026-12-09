# parse

`parse_records(raw)` turns CSV text into a list of rows.

```python
from parse import parse_records
parse_records("a,b\nc,d")  # [["a", "b"], ["c", "d"]]
```

## Tests

```bash
python -m pytest tests -q
```
