# SeasideTools
A GUI launcher for executing Python scripts

## Requirements
* `Python 3.x`
* `PySide6`

## Adding New Scripts

1.  Place your `.py` file inside the `/script` directory.
2.  Add `METADATA` information about your script.

### Metadata Example:

```python
METADATA = {
    "Name": "Tool name",
    "Version": "1.0.0",
    "Category": "Category/Sub-category",
    "Description": "Description goes here",
    "Creators": "Developer name",
    "Contributors": ["ContributorA", "Colleague B"]
}
```