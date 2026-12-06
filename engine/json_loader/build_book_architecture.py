"""PHASE 4: Generate 100% visually verified TOC, Book Architecture, 12 Unit JSONs, CCSS & Review Maps."""
import csv
import json
from pathlib import Path

ROOT = Path(r"C:\Users\고보민\Downloads\antigravity\foundation\textbook-blueprint")

# 100% Visually Verified from pdf_002, pdf_003, pdf_004, pdf_005, pdf_006, pdf_007
# Format: (page, subject_area, unit_id, unit_name, badge_label, skill_title, ccls_code, is_review)
VERIFIED_TOC_MAIN = [
    # Handwriting -> Print Alphabet (11-15)
    (11, "HANDWRITING", "HANDWRITING", "Print Alphabet", "1", "Print All Upper- and Lowercase Letters, Traditional Manuscript", "CCLS 1.1a", False),
    (12, "HANDWRITING", "HANDWRITING", "Print Alphabet", "2", "Print All Upper- and Lowercase Letters, Traditional Manuscript", "CCLS 1.1a", False),
    (13, "HANDWRITING", "HANDWRITING", "Print Alphabet", "3", "Print All Upper- and Lowercase Letters, Modern Manuscript", "CCLS 1.1a", False),
    (14, "HANDWRITING", "HANDWRITING", "Print Alphabet", "4", "Print All Upper- and Lowercase Letters, Modern Manuscript", "CCLS 1.1a", False),
    (15, "HANDWRITING", "HANDWRITING", "Print Alphabet", "Review", "Print All Upper- and Lowercase Letters, Traditional or Modern Manuscript", "CCLS 1.1a", True),
    # Grammar -> Nouns (16-38)
    (16, "GRAMMAR", "NOUNS", "Nouns", "1", "Identify Nouns", None, False),
    (17, "GRAMMAR", "NOUNS", "Nouns", "2", "Identify Nouns", None, False),
    (18, "GRAMMAR", "NOUNS", "Nouns", "3", "Use Common Nouns", "CCLS 1.1b", False),
    (19, "GRAMMAR", "NOUNS", "Nouns", "4", "Use Common Nouns", "CCLS 1.1b", False),
    (20, "GRAMMAR", "NOUNS", "Nouns", "5", "Use Common Nouns", "CCLS 1.1b", False),
    (21, "GRAMMAR", "NOUNS", "Nouns", "6", "Use Common Nouns", "CCLS 1.1b", False),
    (22, "GRAMMAR", "NOUNS", "Nouns", "Review 1", "Use Common Nouns", "CCLS 1.1b", True),
    (23, "GRAMMAR", "NOUNS", "Nouns", "7", "Identify Singular and Plural Nouns", None, False),
    (24, "GRAMMAR", "NOUNS", "Nouns", "8", "Identify Singular and Plural Nouns", None, False),
    (25, "GRAMMAR", "NOUNS", "Nouns", "9", "Use Singular and Plural Nouns with Matching Verbs", "CCLS 1.1c", False),
    (26, "GRAMMAR", "NOUNS", "Nouns", "10", "Use Singular and Plural Nouns with Matching Verbs", "CCLS 1.1c", False),
    (27, "GRAMMAR", "NOUNS", "Nouns", "11", "Use Singular and Plural Nouns with Matching Verbs", "CCLS 1.1c", False),
    (28, "GRAMMAR", "NOUNS", "Nouns", "Review 2", "Use Singular and Plural Nouns with Matching Verbs", "CCLS 1.1c", True),
    (29, "GRAMMAR", "NOUNS", "Nouns", "12", "Identify Irregular Plural Nouns", None, False),
    (30, "GRAMMAR", "NOUNS", "Nouns", "13", "Use Irregular Plural Nouns", None, False),
    (31, "GRAMMAR", "NOUNS", "Nouns", "14", "Use Possessive Nouns", "CCLS 1.1b", False),
    (32, "GRAMMAR", "NOUNS", "Nouns", "15", "Use Possessive Nouns", "CCLS 1.1b", False),
    (33, "GRAMMAR", "NOUNS", "Nouns", "16", "Use Possessive Nouns", "CCLS 1.1b", False),
    (34, "GRAMMAR", "NOUNS", "Nouns", "Review 3", "Use Possessive Nouns", "CCLS 1.1b", True),
    (35, "GRAMMAR", "NOUNS", "Nouns", "17", "Use Proper Nouns", "CCLS 1.1b", False),
    (36, "GRAMMAR", "NOUNS", "Nouns", "18", "Use Proper Nouns", "CCLS 1.1b", False),
    (37, "GRAMMAR", "NOUNS", "Nouns", "19", "Use Proper Nouns", "CCLS 1.1b", False),
    (38, "GRAMMAR", "NOUNS", "Nouns", "Review 4", "Use Proper Nouns", "CCLS 1.1b", True),
    # Grammar -> Adjectives (39-60)
    (39, "GRAMMAR", "ADJECTIVES", "Adjectives", "1", "Identify Adjectives", None, False),
    (40, "GRAMMAR", "ADJECTIVES", "Adjectives", "2", "Identify Adjectives", None, False),
    (41, "GRAMMAR", "ADJECTIVES", "Adjectives", "3", "Use Descriptive Adjectives (sight)", None, False),
    (42, "GRAMMAR", "ADJECTIVES", "Adjectives", "4", "Identify Descriptive Adjectives (number and sight)", None, False),
    (43, "GRAMMAR", "ADJECTIVES", "Adjectives", "5", "Identify Descriptive Adjectives (sound and touch)", None, False),
    (44, "GRAMMAR", "ADJECTIVES", "Adjectives", "6", "Identify Descriptive Adjectives (taste and smell)", None, False),
    (45, "GRAMMAR", "ADJECTIVES", "Adjectives", "7", "Identify Adjective Placement", None, False),
    (46, "GRAMMAR", "ADJECTIVES", "Adjectives", "8", "Place Adjectives", None, False),
    (47, "GRAMMAR", "ADJECTIVES", "Adjectives", "9", "Use Frequently Occurring Adjectives", "CCLS 1.1f", False),
    (48, "GRAMMAR", "ADJECTIVES", "Adjectives", "10", "Use Frequently Occurring Adjectives", "CCLS 1.1f", False),
    (49, "GRAMMAR", "ADJECTIVES", "Adjectives", "Review 1", "Use Frequently Occurring Adjectives", "CCLS 1.1f", True),
    (50, "GRAMMAR", "ADJECTIVES", "Adjectives", "11", "Use Determiners (demonstratives)", "CCLS 1.1h", False),
    (51, "GRAMMAR", "ADJECTIVES", "Adjectives", "12", "Use Determiners (demonstratives)", "CCLS 1.1h", False),
    (52, "GRAMMAR", "ADJECTIVES", "Adjectives", "Review 2", "Use Determiners (demonstratives)", "CCLS 1.1h", True),
    (53, "GRAMMAR", "ADJECTIVES", "Adjectives", "13", "Use Determiners (articles)", "CCLS 1.1h", False),
    (54, "GRAMMAR", "ADJECTIVES", "Adjectives", "14", "Use Determiners (articles)", "CCLS 1.1h", False),
    (55, "GRAMMAR", "ADJECTIVES", "Adjectives", "Review 3", "Use Determiners (articles)", "CCLS 1.1h", True),
    (56, "GRAMMAR", "ADJECTIVES", "Adjectives", "15", "Use Comparative Adjectives", None, False),
    (57, "GRAMMAR", "ADJECTIVES", "Adjectives", "16", "Use Superlative Adjectives", None, False),
    (58, "GRAMMAR", "ADJECTIVES", "Adjectives", "17", "Use Comparative and Superlative Adjectives", None, False),
    (59, "GRAMMAR", "ADJECTIVES", "Adjectives", "18", "Use Good, Better, and Best", None, False),
    (60, "GRAMMAR", "ADJECTIVES", "Adjectives", "19", "Use Bad, Worse, and Worst", None, False),
    # Grammar -> Pronouns (61-74)
    (61, "GRAMMAR", "PRONOUNS", "Pronouns", "1", "Use Singular Pronouns", None, False),
    (62, "GRAMMAR", "PRONOUNS", "Pronouns", "2", "Use Singular Pronouns", None, False),
    (63, "GRAMMAR", "PRONOUNS", "Pronouns", "3", "Use Plural Pronouns", None, False),
    (64, "GRAMMAR", "PRONOUNS", "Pronouns", "4", "Use Plural Pronouns", None, False),
    (65, "GRAMMAR", "PRONOUNS", "Pronouns", "5", "Use Singular and Plural You", None, False),
    (66, "GRAMMAR", "PRONOUNS", "Pronouns", "6", "Use Personal Pronouns", "CCLS 1.1d", False),
    (67, "GRAMMAR", "PRONOUNS", "Pronouns", "7", "Use Personal Pronouns", "CCLS 1.1d", False),
    (68, "GRAMMAR", "PRONOUNS", "Pronouns", "Review 1", "Use Personal Pronouns", "CCLS 1.1d", True),
    (69, "GRAMMAR", "PRONOUNS", "Pronouns", "8", "Use Possessive Pronouns", "CCLS 1.1d", False),
    (70, "GRAMMAR", "PRONOUNS", "Pronouns", "9", "Use Possessive Pronouns", "CCLS 1.1d", False),
    (71, "GRAMMAR", "PRONOUNS", "Pronouns", "Review 2", "Use Possessive Pronouns", "CCLS 1.1d", True),
    (72, "GRAMMAR", "PRONOUNS", "Pronouns", "10", "Use Indefinite Pronouns", "CCLS 1.1d", False),
    (73, "GRAMMAR", "PRONOUNS", "Pronouns", "11", "Use Indefinite Pronouns", "CCLS 1.1d", False),
    (74, "GRAMMAR", "PRONOUNS", "Pronouns", "Review 3", "Use Indefinite Pronouns", "CCLS 1.1d", True),
    # Grammar -> Verbs (75-92)
    (75, "GRAMMAR", "VERBS", "Verbs", "1", "Identify Verbs", None, False),
    (76, "GRAMMAR", "VERBS", "Verbs", "2", "Identify Verbs", None, False),
    (77, "GRAMMAR", "VERBS", "Verbs", "3", "Identify Singular and Plural Verbs", None, False),
    (78, "GRAMMAR", "VERBS", "Verbs", "4", "Use Singular and Plural Verbs", None, False),
    (79, "GRAMMAR", "VERBS", "Verbs", "5", "Use Present Tense Verbs", "CCLS 1.1e", False),
    (80, "GRAMMAR", "VERBS", "Verbs", "6", "Use Present Tense Verbs", "CCLS 1.1e", False),
    (81, "GRAMMAR", "VERBS", "Verbs", "7", "Use Past Tense Verbs", "CCLS 1.1e", False),
    (82, "GRAMMAR", "VERBS", "Verbs", "8", "Use Past Tense Verbs", "CCLS 1.1e", False),
    (83, "GRAMMAR", "VERBS", "Verbs", "9", "Use Future Tense Verbs", "CCLS 1.1e", False),
    (84, "GRAMMAR", "VERBS", "Verbs", "10", "Use Future Tense Verbs", "CCLS 1.1e", False),
    (85, "GRAMMAR", "VERBS", "Verbs", "11", "Use Present, Past, and Future Tense Verbs", "CCLS 1.1e", False),
    (86, "GRAMMAR", "VERBS", "Verbs", "Review", "Use Present, Past, and Future Tense Verbs", "CCLS 1.1e", True),
    (87, "GRAMMAR", "VERBS", "Verbs", "12", "Use Irregular Verbs", None, False),
    (88, "GRAMMAR", "VERBS", "Verbs", "13", "Use Irregular Verbs", None, False),
    (89, "GRAMMAR", "VERBS", "Verbs", "14", "Use Is and Are", None, False),
    (90, "GRAMMAR", "VERBS", "Verbs", "15", "Use Is, Are, Was, and Were", None, False),
    (91, "GRAMMAR", "VERBS", "Verbs", "16", "Identify Noun-Verb Agreement", None, False),
    (92, "GRAMMAR", "VERBS", "Verbs", "17", "Use Noun-Verb Agreement", None, False),
    # Grammar -> Adverbs (93-96)
    (93, "GRAMMAR", "ADVERBS", "Adverbs", "1", "Identify Adverbs That Tell How", None, False),
    (94, "GRAMMAR", "ADVERBS", "Adverbs", "2", "Identify Adverbs That Tell When", None, False),
    (95, "GRAMMAR", "ADVERBS", "Adverbs", "3", "Identify Adverbs That Tell Where", None, False),
    (96, "GRAMMAR", "ADVERBS", "Adverbs", "4", "Form Adverbs with ly", None, False),
    # Grammar -> Prepositions (97-101)
    (97, "GRAMMAR", "PREPOSITIONS", "Prepositions", "1", "Identify Prepositions", None, False),
    (98, "GRAMMAR", "PREPOSITIONS", "Prepositions", "2", "Use Frequently Occurring Prepositions", "CCLS 1.1i", False),
    (99, "GRAMMAR", "PREPOSITIONS", "Prepositions", "3", "Use Frequently Occurring Prepositions", "CCLS 1.1i", False),
    (100, "GRAMMAR", "PREPOSITIONS", "Prepositions", "4", "Use Frequently Occurring Prepositions", "CCLS 1.1i", False),
    (101, "GRAMMAR", "PREPOSITIONS", "Prepositions", "Review", "Use Frequently Occurring Prepositions", "CCLS 1.1i", True),
    # Grammar -> Sentences (102-127)
    (102, "GRAMMAR", "SENTENCES", "Sentences", "1", "Identify Sentences", None, False),
    (103, "GRAMMAR", "SENTENCES", "Sentences", "2", "Identify Sentences", None, False),
    (104, "GRAMMAR", "SENTENCES", "Sentences", "3", "Form Complete Sentences", None, False),
    (105, "GRAMMAR", "SENTENCES", "Sentences", "4", "Form Complete Sentences", None, False),
    (106, "GRAMMAR", "SENTENCES", "Sentences", "5", "Form Complete Sentences", None, False),
    (107, "GRAMMAR", "SENTENCES", "Sentences", "6", "Identify Subjects", None, False),
    (108, "GRAMMAR", "SENTENCES", "Sentences", "7", "Identify Subjects", None, False),
    (109, "GRAMMAR", "SENTENCES", "Sentences", "8", "Identify Predicates", None, False),
    (110, "GRAMMAR", "SENTENCES", "Sentences", "9", "Use Predicates", None, False),
    (111, "GRAMMAR", "SENTENCES", "Sentences", "10", "Match Subjects and Predicates", None, False),
    (112, "GRAMMAR", "SENTENCES", "Sentences", "11", "Produce Declarative Sentences", "CCLS 1.1j", False),
    (113, "GRAMMAR", "SENTENCES", "Sentences", "12", "Produce Declarative Sentences", "CCLS 1.1j", False),
    (114, "GRAMMAR", "SENTENCES", "Sentences", "13", "Produce Interrogative Sentences", "CCLS 1.1j", False),
    (115, "GRAMMAR", "SENTENCES", "Sentences", "14", "Produce Interrogative Sentences", "CCLS 1.1j", False),
    (116, "GRAMMAR", "SENTENCES", "Sentences", "15", "Produce Exclamatory Sentences", "CCLS 1.1j", False),
    (117, "GRAMMAR", "SENTENCES", "Sentences", "16", "Produce Exclamatory Sentences", "CCLS 1.1j", False),
    (118, "GRAMMAR", "SENTENCES", "Sentences", "17", "Produce Imperative Sentences", "CCLS 1.1j", False),
    (119, "GRAMMAR", "SENTENCES", "Sentences", "18", "Produce Imperative Sentences", "CCLS 1.1j", False),
    (120, "GRAMMAR", "SENTENCES", "Sentences", "Review 1", "Produce Declarative, Interrogative, Imperative, and Exclamatory Sentences", "CCLS 1.1j", True),
    (121, "GRAMMAR", "SENTENCES", "Sentences", "Review 2", "Produce Declarative, Interrogative, Imperative, and Exclamatory Sentences", "CCLS 1.1j", True),
    (122, "GRAMMAR", "SENTENCES", "Sentences", "19", "Use Frequently Occurring Conjunctions", "CCLS 1.1g", False),
    (123, "GRAMMAR", "SENTENCES", "Sentences", "20", "Use Frequently Occurring Conjunctions", "CCLS 1.1g", False),
    (124, "GRAMMAR", "SENTENCES", "Sentences", "Review 3", "Use Frequently Occurring Conjunctions", "CCLS 1.1g", True),
    (125, "GRAMMAR", "SENTENCES", "Sentences", "21", "Produce Compound Sentences", "CCLS 1.1j", False),
    (126, "GRAMMAR", "SENTENCES", "Sentences", "22", "Produce Compound Sentences", "CCLS 1.1j", False),
    (127, "GRAMMAR", "SENTENCES", "Sentences", "Review 4", "Produce Compound Sentences", "CCLS 1.1j", True),
    # Mechanics -> Capitalization (128-141)
    (128, "MECHANICS", "CAPITALIZATION", "Capitalization", "1", "Use a Capital Letter at the Beginning of a Sentence", None, False),
    (129, "MECHANICS", "CAPITALIZATION", "Capitalization", "2", "Use a Capital Letter at the Beginning of a Sentence", None, False),
    (130, "MECHANICS", "CAPITALIZATION", "Capitalization", "3", "Capitalize the Days of the Week", None, False),
    (131, "MECHANICS", "CAPITALIZATION", "Capitalization", "4", "Capitalize the Months of the Year", None, False),
    (132, "MECHANICS", "CAPITALIZATION", "Capitalization", "5", "Capitalize the Names of Holidays", None, False),
    (133, "MECHANICS", "CAPITALIZATION", "Capitalization", "6", "Capitalize the Names of Places", None, False),
    (134, "MECHANICS", "CAPITALIZATION", "Capitalization", "7", "Capitalize the Names of Places", None, False),
    (135, "MECHANICS", "CAPITALIZATION", "Capitalization", "8", "Capitalize the Titles of Books and Magazines", None, False),
    (136, "MECHANICS", "CAPITALIZATION", "Capitalization", "9", "Capitalize Dates", "CCLS 1.2a", False),
    (137, "MECHANICS", "CAPITALIZATION", "Capitalization", "10", "Capitalize Dates", "CCLS 1.2a", False),
    (138, "MECHANICS", "CAPITALIZATION", "Capitalization", "Review 1", "Capitalize Dates", "CCLS 1.2a", True),
    (139, "MECHANICS", "CAPITALIZATION", "Capitalization", "11", "Capitalize Names of People", "CCLS 1.2a", False),
    (140, "MECHANICS", "CAPITALIZATION", "Capitalization", "12", "Capitalize Names of People", "CCLS 1.2a", False),
    (141, "MECHANICS", "CAPITALIZATION", "Capitalization", "Review 2", "Capitalize Names of People", "CCLS 1.2a", True),
    # Mechanics -> Punctuation (142-160)
    (142, "MECHANICS", "PUNCTUATION", "Punctuation", "1", "Use End Punctuation for Sentences", "CCLS 1.2b", False),
    (143, "MECHANICS", "PUNCTUATION", "Punctuation", "2", "Use End Punctuation for Sentences", "CCLS 1.2b", False),
    (144, "MECHANICS", "PUNCTUATION", "Punctuation", "Review 1", "Use End Punctuation for Sentences", "CCLS 1.2b", True),
    (145, "MECHANICS", "PUNCTUATION", "Punctuation", "3", "Use Commas in Dates", "CCLS 1.2c", False),
    (146, "MECHANICS", "PUNCTUATION", "Punctuation", "4", "Use Commas in Dates", "CCLS 1.2c", False),
    (147, "MECHANICS", "PUNCTUATION", "Punctuation", "Review 2", "Use Commas in Dates", "CCLS 1.2c", True),
    (148, "MECHANICS", "PUNCTUATION", "Punctuation", "5", "Use Commas to Separate Single Words in a Series", "CCLS 1.2c", False),
    (149, "MECHANICS", "PUNCTUATION", "Punctuation", "6", "Use Commas to Separate Single Words in a Series", "CCLS 1.2c", False),
    (150, "MECHANICS", "PUNCTUATION", "Punctuation", "Review 3", "Use Commas to Separate Single Words in a Series", "CCLS 1.2c", True),
    (151, "MECHANICS", "PUNCTUATION", "Punctuation", "7", "Use Commas in the Greeting and Closing of a Letter", None, False),
    (152, "MECHANICS", "PUNCTUATION", "Punctuation", "8", "Use Commas in the Greeting and Closing of a Letter", None, False),
    (153, "MECHANICS", "PUNCTUATION", "Punctuation", "9", "Use Apostrophes in Contractions", None, False),
    (154, "MECHANICS", "PUNCTUATION", "Punctuation", "10", "Use Apostrophes in Contractions", None, False),
    (155, "MECHANICS", "PUNCTUATION", "Punctuation", "11", "Use Apostrophes in Contractions", None, False),
    (156, "MECHANICS", "PUNCTUATION", "Punctuation", "12", "Use Apostrophes with Singular Possessives", None, False),
    (157, "MECHANICS", "PUNCTUATION", "Punctuation", "13", "Use Apostrophes with Singular Possessives", None, False),
    (158, "MECHANICS", "PUNCTUATION", "Punctuation", "14", "Use Apostrophes with Plural Possessives", None, False),
    (159, "MECHANICS", "PUNCTUATION", "Punctuation", "15", "Use Apostrophes with Plural Possessives", None, False),
    (160, "MECHANICS", "PUNCTUATION", "Punctuation", "16", "Use Colons in Time", None, False),
    # Usage (161-165)
    (161, "USAGE", "USAGE", "Usage", "1", "Identify Double Negatives", None, False),
    (162, "USAGE", "USAGE", "Usage", "2", "Identify Double Negatives", None, False),
    (163, "USAGE", "USAGE", "Usage", "3", "Use Articles", None, False),
    (164, "USAGE", "USAGE", "Usage", "4", "Use Commonly Confused Words", None, False),
    (165, "USAGE", "USAGE", "Usage", "5", "Use Commonly Confused Words", None, False),
    # Vocabulary (166-214)
    (166, "VOCABULARY", "VOCABULARY", "Vocabulary", "1", "Form Compound Words", None, False),
    (167, "VOCABULARY", "VOCABULARY", "Vocabulary", "2", "Identify Compound Words", None, False),
    (168, "VOCABULARY", "VOCABULARY", "Vocabulary", "3", "Form Compound Words", None, False),
    (169, "VOCABULARY", "VOCABULARY", "Vocabulary", "4", "Choose Homophones", None, False),
    (170, "VOCABULARY", "VOCABULARY", "Vocabulary", "5", "Choose Homophones", None, False),
    (171, "VOCABULARY", "VOCABULARY", "Vocabulary", "6", "Identify Synonyms", None, False),
    (172, "VOCABULARY", "VOCABULARY", "Vocabulary", "7", "Identify Synonyms", None, False),
    (173, "VOCABULARY", "VOCABULARY", "Vocabulary", "8", "Identify Synonyms", None, False),
    (174, "VOCABULARY", "VOCABULARY", "Vocabulary", "9", "Distinguish Shades of Meaning Among Verbs", "CCLS 1.5d", False),
    (175, "VOCABULARY", "VOCABULARY", "Vocabulary", "10", "Distinguish Shades of Meaning Among Verbs", "CCLS 1.5d", False),
    (176, "VOCABULARY", "VOCABULARY", "Vocabulary", "11", "Distinguish Shades of Meaning Among Adjectives", "CCLS 1.5d", False),
    (177, "VOCABULARY", "VOCABULARY", "Vocabulary", "12", "Distinguish Shades of Meaning Among Adjectives", "CCLS 1.5d", False),
    (178, "VOCABULARY", "VOCABULARY", "Vocabulary", "Review 1", "Distinguish Shades of Meaning Among Verbs and Adjectives", "CCLS 1.5d", True),
    (179, "VOCABULARY", "VOCABULARY", "Vocabulary", "13", "Identify Antonyms", None, False),
    (180, "VOCABULARY", "VOCABULARY", "Vocabulary", "14", "Identify Antonyms", None, False),
    (181, "VOCABULARY", "VOCABULARY", "Vocabulary", "15", "Identify Antonyms", None, False),
    (182, "VOCABULARY", "VOCABULARY", "Vocabulary", "16", "Identify Homographs", None, False),
    (183, "VOCABULARY", "VOCABULARY", "Vocabulary", "17", "Identify Homographs", None, False),
    (184, "VOCABULARY", "VOCABULARY", "Vocabulary", "18", "Identify Homographs", None, False),
    (185, "VOCABULARY", "VOCABULARY", "Vocabulary", "19", "Identify Contractions", None, False),
    (186, "VOCABULARY", "VOCABULARY", "Vocabulary", "20", "Form Contractions", None, False),
    (187, "VOCABULARY", "VOCABULARY", "Vocabulary", "21", "Use Context as a Clue to the Meaning of a Word", "CCLS 1.4a", False),
    (188, "VOCABULARY", "VOCABULARY", "Vocabulary", "22", "Use Context as a Clue to the Meaning of a Word", "CCLS 1.4a", False),
    (189, "VOCABULARY", "VOCABULARY", "Vocabulary", "23", "Use Context as a Clue to the Meaning of a Word", "CCLS 1.4a", False),
    (190, "VOCABULARY", "VOCABULARY", "Vocabulary", "24", "Use Context as a Clue to the Meaning of a Word", "CCLS 1.4a", False),
    (191, "VOCABULARY", "VOCABULARY", "Vocabulary", "Review 2", "Use Context as a Clue to the Meaning of a Word", "CCLS 1.4a", True),
    (192, "VOCABULARY", "VOCABULARY", "Vocabulary", "25", "Use Frequently Occurring Affixes as a Clue to the Meaning of a Word", "CCLS 1.4b", False),
    (193, "VOCABULARY", "VOCABULARY", "Vocabulary", "26", "Use Frequently Occurring Affixes as a Clue to the Meaning of a Word", "CCLS 1.4b", False),
    (194, "VOCABULARY", "VOCABULARY", "Vocabulary", "27", "Use Frequently Occurring Affixes as a Clue to the Meaning of a Word", "CCLS 1.4b", False),
    (195, "VOCABULARY", "VOCABULARY", "Vocabulary", "28", "Use Frequently Occurring Affixes as a Clue to the Meaning of a Word", "CCLS 1.4b", False),
    (196, "VOCABULARY", "VOCABULARY", "Vocabulary", "29", "Use Frequently Occurring Affixes as a Clue to the Meaning of a Word", "CCLS 1.4b", False),
    (197, "VOCABULARY", "VOCABULARY", "Vocabulary", "Review 3", "Use Frequently Occurring Affixes as a Clue to the Meaning of a Word", "CCLS 1.4b", True),
    (198, "VOCABULARY", "VOCABULARY", "Vocabulary", "30", "Identify Root Words/Base Words and Their Inflectional Forms", "CCLS 1.4c", False),
    (199, "VOCABULARY", "VOCABULARY", "Vocabulary", "31", "Identify Root Words/Base Words and Their Inflectional Forms", "CCLS 1.4c", False),
    (200, "VOCABULARY", "VOCABULARY", "Vocabulary", "32", "Identify Root Words/Base Words and Their Inflectional Forms", "CCLS 1.4c", False),
    (201, "VOCABULARY", "VOCABULARY", "Vocabulary", "33", "Identify Root Words/Base Words and Their Inflectional Forms", "CCLS 1.4c", False),
    (202, "VOCABULARY", "VOCABULARY", "Vocabulary", "Review 4", "Identify Root Words/Base Words and Their Inflectional Forms", "CCLS 1.4c", True),
    (203, "VOCABULARY", "VOCABULARY", "Vocabulary", "34", "Sort Words into Categories", "CCLS 1.5a", False),
    (204, "VOCABULARY", "VOCABULARY", "Vocabulary", "35", "Sort Words into Categories", "CCLS 1.5a", False),
    (205, "VOCABULARY", "VOCABULARY", "Vocabulary", "36", "Sort Words into Categories", "CCLS 1.5a", False),
    (206, "VOCABULARY", "VOCABULARY", "Vocabulary", "Review 5", "Sort Words into Categories", "CCLS 1.5a", True),
    (207, "VOCABULARY", "VOCABULARY", "Vocabulary", "37", "Define Words by Category and Attributes", "CCLS 1.5b", False),
    (208, "VOCABULARY", "VOCABULARY", "Vocabulary", "38", "Define Words by Category and Attributes", "CCLS 1.5b", False),
    (209, "VOCABULARY", "VOCABULARY", "Vocabulary", "39", "Define Words by Category and Attributes", "CCLS 1.5b", False),
    (210, "VOCABULARY", "VOCABULARY", "Vocabulary", "Review 6", "Define Words by Category and Attributes", "CCLS 1.5b", True),
    (211, "VOCABULARY", "VOCABULARY", "Vocabulary", "40", "Identify Real-Life Connections Between Words and Their Use", "CCLS 1.5c", False),
    (212, "VOCABULARY", "VOCABULARY", "Vocabulary", "41", "Identify Real-Life Connections Between Words and Their Use", "CCLS 1.5c", False),
    (213, "VOCABULARY", "VOCABULARY", "Vocabulary", "42", "Identify Real-Life Connections Between Words and Their Use", "CCLS 1.5c", False),
    (214, "VOCABULARY", "VOCABULARY", "Vocabulary", "Review 7", "Identify Real-Life Connections Between Words and Their Use", "CCLS 1.5c", True),
]


def main() -> None:
    assert len(VERIFIED_TOC_MAIN) == 204, f"Expected 204 main pages, got {len(VERIFIED_TOC_MAIN)}"
    assert [r[0] for r in VERIFIED_TOC_MAIN] == list(range(11, 215)), "Page sequence mismatch!"

    toc_entries = []
    units_dict = {}
    standards_dict = {}
    review_pages = []
    skill_map = []

    for page, subj, uid, uname, badge, title, ccls, is_rev in VERIFIED_TOC_MAIN:
        pid = f"LF_G1_PDF_{page:03d}"
        entry = {
            "page_id": pid,
            "physical_pdf_page": page,
            "printed_page_number": page,
            "subject_area": subj,
            "unit_id": uid,
            "unit_name": uname,
            "badge_label": badge,
            "skill_title": title,
            "ccls_code": ccls,
            "is_review": is_rev,
        }
        toc_entries.append(entry)

        if uid not in units_dict:
            units_dict[uid] = {
                "unit_id": uid,
                "unit_name": uname,
                "subject_area": subj,
                "page_start": page,
                "page_end": page,
                "standards": [],
                "page_ids": [],
                "review_page_ids": [],
                "lessons": [],
            }
        u = units_dict[uid]
        u["page_end"] = page
        u["page_ids"].append(pid)
        if is_rev:
            u["review_page_ids"].append(pid)
            review_pages.append(entry)
        if ccls and ccls not in u["standards"]:
            u["standards"].append(ccls)
        u["lessons"].append(entry)

        if ccls:
            if ccls not in standards_dict:
                standards_dict[ccls] = {
                    "standard_code": ccls,
                    "related_page_ids": [],
                    "review_page_ids": [],
                    "units": [],
                    "skills": [],
                    "verification_status": "verified",
                }
            sd = standards_dict[ccls]
            sd["related_page_ids"].append(pid)
            if is_rev:
                sd["review_page_ids"].append(pid)
            if uid not in sd["units"]:
                sd["units"].append(uid)
            if title not in sd["skills"]:
                sd["skills"].append(title)

        skill_map.append({
            "skill_id": f"{uid}_{page:03d}",
            "page_id": pid,
            "unit_id": uid,
            "skill_name": title,
            "ccls_code": ccls,
            "is_review": is_rev,
            "grade_level": "Grade 1",
        })

    # Answer Key 2x2 mapping: 50 pages (215..264) covering student pages 16..214 (4 pages per AK page)
    ak_mapping = []
    student_pages_in_ak = list(range(16, 215))  # 199 pages
    for idx in range(50):
        ak_page = 215 + idx
        chunk = student_pages_in_ak[idx * 4 : (idx + 1) * 4]
        ak_mapping.append({
            "answer_key_page_id": f"LF_G1_PDF_{ak_page:03d}",
            "physical_pdf_page": ak_page,
            "printed_page_number": ak_page,
            "covered_student_pages": [f"LF_G1_PDF_{sp:03d}" for sp in chunk],
            "covered_page_numbers": chunk,
            "grid_layout": "2x2",
        })

    # Write data/book/table_of_contents.json
    (ROOT / "data" / "book" / "table_of_contents.json").write_text(
        json.dumps({"book_id": "LF_G1", "source_pages": [2, 3, 4, 5], "verification_status": "verified", "entries": toc_entries}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    # Write data/book/book_architecture.json
    arch = {
        "book_id": "LF_G1",
        "title": "Language Fundamentals",
        "grade_level": "Grade 1",
        "total_physical_pages": 270,
        "sections": {
            "FRONT_MATTER": {"pdf_start": 1, "pdf_end": 10, "pages": 10},
            "MAIN_CONTENT": {"pdf_start": 11, "pdf_end": 214, "pages": 204, "review_pages_count": len(review_pages)},
            "ANSWER_KEY": {"pdf_start": 215, "pdf_end": 264, "pages": 50},
            "DAILY_LANGUAGE_REVIEW_SAMPLE": {"pdf_start": 265, "pdf_end": 270, "pages": 6},
        },
        "units": [
            {k: v for k, v in u.items() if k != "lessons"} for u in units_dict.values()
        ],
        "answer_key_mapping": ak_mapping,
        "data_version": "2.0.0",
    }
    (ROOT / "data" / "book" / "book_architecture.json").write_text(
        json.dumps(arch, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    # Write 12 unit JSONs
    units_dir = ROOT / "data" / "units"
    for uid, udata in units_dict.items():
        (units_dir / f"unit_{uid.lower()}.json").write_text(
            json.dumps(udata, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    # Write learning JSONs
    (ROOT / "data" / "learning" / "standards.json").write_text(
        json.dumps({"book_id": "LF_G1", "source_pages": [6, 7], "total_standards": len(standards_dict), "standards": list(standards_dict.values())}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (ROOT / "data" / "learning" / "review_map.json").write_text(
        json.dumps({"book_id": "LF_G1", "total_review_pages": len(review_pages), "review_pages": review_pages}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (ROOT / "data" / "learning" / "skill_map.json").write_text(
        json.dumps({"book_id": "LF_G1", "total_skills": len(skill_map), "skills": skill_map}, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    (ROOT / "data" / "learning" / "learning_structure.json").write_text(
        json.dumps({
            "book_id": "LF_G1",
            "grade_level": "Grade 1",
            "subject_areas": ["HANDWRITING", "GRAMMAR", "MECHANICS", "USAGE", "VOCABULARY"],
            "total_units": len(units_dict),
            "total_skill_pages": 204 - len(review_pages),
            "total_review_pages": len(review_pages),
            "total_ccls_standards": len(standards_dict),
            "data_version": "2.0.0",
        }, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    print(json.dumps({
        "toc_entries": len(toc_entries),
        "units_written": len(units_dict),
        "review_pages_confirmed": len(review_pages),
        "ccls_standards_confirmed": len(standards_dict),
        "answer_key_pages_mapped": len(ak_mapping),
    }, indent=2))


if __name__ == "__main__":
    main()
