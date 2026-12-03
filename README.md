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

## Grammar Configuration

> [!WARNING]
> When modifying the grammar configuration, preserve the order of tense definitions carefully. Tenses are checked in succession, and a broader or earlier match may prevent a later, more specific tense from being detected.

### Custom Tags

| Tag | Text patterns | Required POS tags |
|---|---|---|
| `HAD` | `had` | `VBD` |
| `BEEN` | `been` | `VBN` |
| `GOING` | `going` | `VBG` |
| `BEING` | `being` | `VBG` |
| `WILL` | `will`, `'ll` | `MD` |
| `IS` | `is`, `'s` | `VBZ` |
| `ARE` | `are` | `VBP` |
| `AM` | `am`, `'m` | `VBP` |
| `BE` | `be` | `VB` |
| `HAS` | `has` | `VBZ` |
| `WAS` | `was` | `VBD` |
| `WERE` | `were` | `VBD` |
| `HAVE` | `have`, `'ve` | `VBP`, `VB` |
| `WOULD` | `would`, `'d` | `MD` |
| `MAY` | `may` | `MD` |
| `MIGHT` | `might` | `MD` |
| `CAN` | `can` | `MD` |
| `COULD` | `could` | `MD` |
| `SHALL` | `shall` | `MD` |
| `SHOULD` | `should` | `MD` |
| `MUST` | `must` | `MD` |
| `OUGHT` | `ought` | `MD` |

### Detectable Tenses

| Tense | Structure | Example sentences |
|---|---|---|
| `conditional_perfect_continuous` | `WOULD HAVE BEEN VBG` | *I would have been watching the movie.* |
| `conditional_perfect` | `WOULD HAVE VBN` | *I would have watched the movie.* |
| `conditional_continuous` | `WOULD BE VBG` | *I would be watching the movie.* |
| `conditional_simple` | `WOULD VB` | *I would watch the movie.* |
| `future_continuous_passive` | `WILL BE BEING VBN` | *The movie will be being watched.* |
| `future_perfect_continuous` | `WILL HAVE BEEN VBG` | *I will have been watching the movie (all day).* |
| `future_perfect_simple` | `WILL HAVE VBN` | *I will have watched the movie (by tonight).* |
| `future_continuous` | `WILL BE VBG` | *I will be watching the movie.* |
| `will_future` | `WILL VB` | *I will watch the movie.* |
| `going_to_future` | `[AM / IS / ARE] GOING TO VB` | *I am going to watch the movie.*<br>*She is going to watch the movie.*<br>*They are going to watch the movie.* |
| `present_continuous_passive` | `[AM / IS / ARE] BEING VBN` | *The movie is being watched.*<br>*The movies are being watched.*<br>*I am being watched.* |
| `present_continuous` | `[AM / IS / ARE] VBG` | *I am watching the movie.*<br>*She is watching the movie.*<br>*They are watching the movie.* |
| `can_present_passive` | `CAN BE VBN` | *The movie can be watched.* |
| `can_present` | `CAN VB` | *I can watch the movie.* |
| `could_past_passive` | `COULD BE VBN` | *The movie could be watched.* |
| `could_past` | `COULD VB` | *I could watch the movie.* |
| `Might_passive` | `[MAY / MIGHT] BE VBN` | *The movie may be watched.*<br>*The movie might be watched.* |
| `Might` | `[MAY / MIGHT] VB` | *I may watch the movie.*<br>*I might watch the movie.* |
| `Should_passive` | `[SHALL / SHOULD] BE VBN` | *The movie should be watched.* |
| `Should` | `[SHALL / SHOULD] VB` | *I should watch the movie.*<br>*I shall watch the movie.* |
| `past_continuous_passive` | `[WAS / WERE] BEING VBN` | *The movie was being watched.*<br>*The movies were being watched.* |
| `past_continuous` | `[WAS / WERE] VBG` | *I was watching the movie.*<br>*They were watching the movie.* |
| `present_perfect_continuous_passive` | `[HAS / HAVE] BEEN BEING VBN` | *The movie has been being watched.*<br>*The movies have been being watched.* |
| `present_perfect_continuous` | `[HAS / HAVE] BEEN VBG` | *I have been watching the movie.*<br>*She has been watching the movie.* |
| `present_perfect_passive` | `[HAS / HAVE] BEEN VBN` | *The movie has been watched.*<br>*The movies have been watched.* |
| `present_perfect` | `[HAS / HAVE] VBN` | *I have watched the movie.*<br>*She has watched the movie.* |
| `past_perfect_continuous_passive` | `HAD BEEN BEING VBN` | *The movie had been being watched.* |
| `past_perfect_continuous` | `HAD BEEN VBG` | *I had been watching the movie (for an hour).* |
| `past_perfect_passive` | `HAD BEEN VBN` | *The movie had been watched.* |
| `past_perfect` | `HAD VBN` | *I had watched the movie (before you arrived).* |
| `past_simple_passive` | `[WAS / WERE] VBN` | *The movie was watched.*<br>*The movies were watched.* |
| `present_simple_passive` | `[AM / IS / ARE] VBN` | *The movie is watched.*<br>*The movies are watched.*<br>*I am watched.* |
| `present_simple` | `[VBP / VBZ]` | *I watch the movie.* |
| `infinitive` | `TO VB` | *I (like) to watch the movie.* |
