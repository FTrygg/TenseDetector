"""English tense detection implemented with spaCy and NLTK."""

from __future__ import annotations

import re
import tomllib
from pathlib import Path
from typing import Sequence

import nltk
import spacy


class TenseDetector:
    """Detect English verb tenses in text."""

    class CustomToken:
        custom_tokens: list["TenseDetector.CustomToken"] = []

        def __init__(
            self,
            token_tag: str,
            text_pattern: list[str],
            required_tag: list[str],
        ) -> None:
            self.token_tag = token_tag
            self.text_pattern = text_pattern
            self.required_tag = required_tag
            TenseDetector.CustomToken.custom_tokens.append(self)

    class _Tense:
        def __init__(
            self,
            name: str,
            tense_structure: list[str | list[str]],
            examples: list[str] | None = None,
        ) -> None:
            self.tense_name = name
            self.tense_structure = tense_structure
            self.examples = examples or [""]

        def get_tense_structure(self) -> str:
            parts: list[str] = []
            for element in self.tense_structure:
                elements = element if isinstance(element, list) else [element]
                sub_elements: list[str] = []
                for tag in elements:
                    sub_elements.append(tag)
                    sub_elements.extend(
                        special_tag.token_tag
                        for special_tag in TenseDetector.CustomToken.custom_tokens
                        if tag in special_tag.required_tag
                    )
                parts.append(f"<{ '|'.join(dict.fromkeys(sub_elements)) }>")
            return "{" + "".join(parts) + "+}"

    def __init__(
        self,
        config_path: str | Path | None = None,
        spacy_model: str = "en_core_web_sm",
    ) -> None:
        self._nlp = spacy.load(spacy_model)
        self._ruler = self._nlp.get_pipe("attribute_ruler")
        self._tag_filters = ["VBG", "VBN", "VB", "TO", "VBP", "VBZ", "VBD", "NNS"]
        self._config_path = (
            Path(config_path)
            if config_path is not None
            else Path(__file__).with_name("data") / "tense_config.toml"
        )

        TenseDetector.CustomToken.custom_tokens = []
        self._config = self._load_config()
        self._set_custom_tags()

        self._tenses: list[TenseDetector._Tense] = []
        self.tense_names: list[str] = []
        self._tenses_grammar = ""
        self._set_tense_grammar()
        self._parser = nltk.RegexpParser(self._tenses_grammar)

    def _load_config(self) -> dict:
        with self._config_path.open("rb") as config_file:
            return tomllib.load(config_file)

    def _set_custom_tags(self) -> None:
        for custom_tag in self._config.get("custom_tags", []):
            TenseDetector.CustomToken(
                custom_tag["tag"],
                custom_tag["patterns"],
                custom_tag["required_tags"],
            )

        for custom_tag in TenseDetector.CustomToken.custom_tokens:
            pattern = [{
                "LOWER": {"IN": custom_tag.text_pattern},
                "TAG": {"IN": custom_tag.required_tag},
            }]
            self._ruler.add(
                patterns=[pattern],
                attrs={"TAG": custom_tag.token_tag},
            )
            self._tag_filters.append(custom_tag.token_tag)

    def _set_tense_grammar(self) -> None:
        for tense_data in self._config.get("tenses", []):
            self._tenses.append(TenseDetector._Tense(
                tense_data["name"],
                tense_data["structure"],
                tense_data.get("examples"),
            ))

        grammar_lines = []
        for tense in self._tenses:
            grammar_lines.append(
                f"{tense.tense_name}: {tense.get_tense_structure()}"
            )
            self.tense_names.append(tense.tense_name)
        self._tenses_grammar = "\n".join(grammar_lines) + "\n"

    def list_tenses(
        self,
        text: str | Sequence[str],
        split_sentences: bool = False,
    ) -> tuple[str, list[str]] | list[tuple[str, list[str]]]:
        """Return detected tenses for a string or a sequence of strings."""
        if isinstance(text, (list, tuple)):
            return self._determine_tenses(list(text))
        if not isinstance(text, str):
            raise TypeError("text must be a string or a list/tuple of strings")
        if split_sentences:
            return self._determine_tenses(self.split_sentences(text))
        return self._determine_tense(text)

    def split_sentences(self, text: str) -> list[str]:
        """Split text at sentence-ending punctuation followed by whitespace."""
        return [
            sentence.strip()
            for sentence in re.split(r"[.!?]\s+(?=[A-Z])", text)
            if sentence.strip()
        ]

    def _determine_tense(self, sentence: str) -> tuple[str, list[str]]:
        doc = self._nlp(sentence)
        filtered_tagged_sentence = [
            (token.text, token.tag_)
            for token in doc
            if token.tag_ in self._tag_filters
        ]
        if not filtered_tagged_sentence:
            return sentence, []

        result = self._parser.parse(filtered_tagged_sentence, trace=0)
        tenses = [
            subtree.label()
            for subtree in result.subtrees()
            if subtree.label() in self.tense_names
        ]
        return sentence, tenses

    def _determine_tenses(
        self,
        sentences: Sequence[str],
    ) -> list[tuple[str, list[str]]]:
        return [self._determine_tense(sentence) for sentence in sentences]

    def check_tense_grammar(self) -> dict[str, list[tuple[str, list[str]]]]:
        """Check every configured example sentence against the detector."""
        return {
            tense.tense_name: [
                self._determine_tense(sentence) for sentence in tense.examples
            ]
            for tense in self._tenses
        }