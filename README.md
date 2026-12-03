# TenseDetector

A Python package for detecting English verb tenses with spaCy and NLTK.

## Installation

```bash
python -m pip install -e .
python -m spacy download en_core_web_sm
```

## Usage

```python
from tense_detector import TenseDetector

detector = TenseDetector()

sentence, tenses = detector.list_tenses("I have watched the movie.")
print(sentence, tenses)

results = detector.list_tenses([
    "I am watching the movie.",
    "She watched the movie.",
])
print(results)

sentences = detector.split_sentences("I am watching. She was resting.")
print(detector.list_tenses(sentences))
```

A custom spaCy model or configuration file can be supplied:

```python
TenseDetector(config_path="path/to/tense_config.toml", spacy_model="en_core_web_sm")
```

## Development

```bash
python -m pip install -e ".[dev]"
pytest
python -m build
```
