# Contributing Guide

Thank you for your interest in contributing to this project!

## Development Setup

1. Fork the repository
2. Clone your fork
3. Install dependencies: `pip install -r requirements.txt`
4. Run tests: `python test_system.py`

## Code Style

- Follow PEP 8 style guide
- Use type hints where appropriate
- Add docstrings to all functions and classes
- Keep functions focused and small

## Testing

Before submitting changes:

```bash
# Run system tests
python test_system.py

# Test with small dataset
python main.py --projects ARROW --reset

# Verify output
ls -lh output/raw/
ls -lh output/transformed/
```

## Adding New Features

### Adding a New Task Type

Edit `transformer/transformer.py`:

```python
def _generate_training_examples(self, issue):
    examples = []
    
    # ... existing tasks ...
    
    # Your new task
    if issue.get("your_field"):
        examples.append({
            "task_type": "your_task_name",
            "instruction": "Your instruction",
            "input": "Your input",
            "output": "Your output",
            "metadata": metadata
        })
    
    return examples
```

### Adding New Projects

Edit `config.py`:

```python
PROJECTS = [
    "KAFKA",
    "SPARK",
    "AIRFLOW",
    "YOUR_PROJECT"  # Add here
]
```

### Adding New Fields

Edit `config.py`:

```python
ISSUE_FIELDS = [
    "summary",
    "description",
    # ... existing fields ...
    "your_new_field"  # Add here
]
```

Then update `scraper.py` to extract the field:

```python
def _extract_issue_data(self, issue):
    issue_data = {
        # ... existing fields ...
        "your_new_field": fields.get("your_new_field")
    }
    return issue_data
```

## Submitting Changes

1. Create a feature branch
2. Make your changes
3. Test thoroughly
4. Commit with clear messages
5. Push to your fork
6. Open a Pull Request

## Pull Request Checklist

- [ ] Code follows style guidelines
- [ ] Tests pass
- [ ] Documentation updated
- [ ] CHANGELOG updated (if applicable)
- [ ] No merge conflicts

## Reporting Issues

When reporting bugs, include:

1. Python version
2. Operating system
3. Steps to reproduce
4. Expected behavior
5. Actual behavior
6. Relevant log excerpts

## Questions?

Open an issue with the "question" label.

