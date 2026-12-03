import re
import tomllib
from pathlib import Path
import nltk
import spacy

class TenseDetector:
    class CustomToken:
        CustomTokens = []
        def __init__(self, token_tag, text_pattern, required_tag):
            self.token_tag = token_tag
            self.text_pattern = text_pattern
            self.required_tag = required_tag
            TenseDetector.CustomToken.CustomTokens.append(self)

    class _Tense:
        def __init__(self, name, tense_structure, examples = [""]):
            self.tense_name = name
            self.tense_structure = tense_structure
            self.examples = examples

        def get_tense_structure(self) -> str:
            """
            Creates a lookup string for the tense, taking into account that special tags might have multiple roles.

            Returns
            -------
            str
                Returns
                String of tense structure.
            """
            tense_structure_string = "{"
            for element in self.tense_structure:
                if isinstance(element, list):
                    sub_elements = []
                    for tag in element:
                        sub_elements.append(tag)
                        sub_elements.extend([specialTag.token_tag for specialTag in TenseDetector.CustomToken.CustomTokens if tag in specialTag.required_tag])

                    tense_structure_string = tense_structure_string + f"<{"|".join(sub_elements)}>"

                else:
                    sub_elements = []
                    sub_elements.append(element)
                    sub_elements.extend([specialTag.token_tag for specialTag in TenseDetector.CustomToken.CustomTokens if element in specialTag.required_tag])
                    tense_structure_string = tense_structure_string + f"<{"|".join(sub_elements)}>"

            tense_structure_string = tense_structure_string + "+}"
            return tense_structure_string

    def __init__(self, config_path=None):
        self._nlp = spacy.load("en_core_web_sm")
        self._ruler = self._nlp.get_pipe("attribute_ruler")
        self._tag_filters = ["VBG", "VBN", "VB", "TO", "VBP", "VBZ", "VBD", "NNS"]
        self._config_path = Path(config_path) if config_path else Path(__file__).with_name("tense_config.toml")

        TenseDetector.CustomToken.CustomTokens = []
        self._config = self._load_config()
        self._setcustom_tags()

        self._tenses = []
        self.tense_names = []
        self._tenses_grammar = ""
        self._set_tense_grammar()


    def _load_config(self) -> dict:
        with self._config_path.open("rb") as config_file:
            return tomllib.load(config_file)

    def _setcustom_tags(self) -> None:
        for custom_tag in self._config.get("custom_tags", []):
            TenseDetector.CustomToken(
                custom_tag["tag"],
                custom_tag["patterns"],
                custom_tag["required_tags"]
            )

        for custom_tag in TenseDetector.CustomToken.CustomTokens:
            pattern = [
                {
                    "LOWER" : {"IN": custom_tag.text_pattern}, 
                    "TAG": {"IN": custom_tag.required_tag}
                }
            ]
            attrs = {"TAG": custom_tag.token_tag}
            self._ruler.add(patterns=[pattern], attrs=attrs)
            self._tag_filters.append(custom_tag.token_tag)

    def _set_tense_grammar(self) -> None:
        for tense_data in self._config.get("tenses", []):
            self._tenses.append(TenseDetector._Tense(
                tense_data["name"],
                tense_data["structure"],
                tense_data.get("examples", [""])
            ))

        for tense in self._tenses:
            self._tenses_grammar = self._tenses_grammar + f"{tense.tense_name}: {tense.get_tense_structure()}\n"
            self.tense_names.append(tense.tense_name)

    def list_tenses(self, text : (str|list[str]), split_sentences=False) -> (tuple[str, list[str]] | tuple[list[str], list[list[str]]]):
        """
        Lists the tenses of a text or list of texts.

        Parameters
        ----------
        text : (str/list[str])
            Text or list of texts to analyze.
        split_sentences : bool
            When passing single string, option to split into sentences.

        Returns
        -------
        tuple[str, list[str]]/tuple[list[str], list[list[str]]]
            If a single, text is passed with ``split_sentences = false`` returns the text and the list of tenses in that text.
            If a list of texts is passed or a text with ``split_sentences = true`` returns the list of sentences and a list of their corresponding tenses.

        Examples
        --------
        >>> list_tenses(["The movie has been watched. The movies have been watched."])
        ('The movie has been watched. The movies have been watched.', ['present_perfect_passive', 'present_perfect_passive'])]
        >>> list_tenses(["The movie has been watched. The movies have been watched."],split_sentences = True)
        [('The movie has been watched. The movies have been watched.', ['present_perfect_passive', 'present_perfect_passive'])]
        >>> list_tenses(["The movie has been watched.", "The movies have been watched."])
        [('The movie has been watched.', ['present_perfect_passive']), ('The movies have been watched.', ['present_perfect_passive'])]
        """

        if isinstance(text, list):
            return self._determine_tenses(text)

        if isinstance(text, str):
            #if its supposed to be split
            if split_sentences:
                sentences = self._split_sentences(text)
                return self._determine_tenses(sentences)
            else:
                return self._determine_tense(text)

    def _check_tense_grammar(self): #check whether the example sentences are all detected
        for tense in self._tenses:
            for sentence in tense.examples:
                print(f"{tense.tense_name}:{self._determine_tense(sentence)}")

    def _split_sentences(self, text : str) -> list[str]:
        return re.split(r"[.!?]\s+(?=[A-Z])", text)

    def _determine_tense(self, sentence : str):
        doc = self._nlp(sentence)
        filtered_tagged_sentence = [(token.text, token.tag_) for token in doc if token.tag_ in self._tag_filters]
        if len(filtered_tagged_sentence) == 0: #if there is nothing left in the sentence
            return "", []
        cp = nltk.RegexpParser(self._tenses_grammar)
        result = cp.parse(filtered_tagged_sentence,trace=0)

        tenses = []
        for subtree in result.subtrees():
            if subtree.label() in self.tense_names:
                tenses.append(subtree.label())

        return sentence, tenses

    def _determine_tenses(self, sentences : list[str]):
        results = []
        for sentence in sentences:
            results.append(self._determine_tense(sentence))

        return results
