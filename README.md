# SeasideTools
A GUI launcher for executing Python scripts

## Requirements
* Latest version of `Python`
* `PySide6`

## Installation
```bash
python -m pip install --upgrade pip
pip install pyside6
```

## Running the Launcher
Use `SeasideTools.bat` or from the terminal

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
