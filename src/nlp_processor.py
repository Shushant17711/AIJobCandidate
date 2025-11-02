"""
NLP Processor Module

This module provides natural language processing functionality for extracting
entities, skills, keywords, and experience information from resume and job description text.
"""

import re
import spacy
from typing import Dict, List, Tuple
from collections import Counter
from src.skill_normalizer import SkillNormalizer
from src.proficiency_detector import ProficiencyDetector


class NLPProcessor:
    """
    Processes text using spaCy to extract entities, skills, keywords, and experience.

    Uses spaCy's pre-trained model for entity recognition and custom logic for
    skill extraction and normalization.
    """

    def __init__(self, model_name: str = "en_core_web_md"):
        """
        Initialize the NLP processor with a spaCy model.

        Args:
            model_name: Name of the spaCy model to load (default: en_core_web_md)

        Raises:
            OSError: If the spaCy model is not installed
        """
        try:
            self.nlp = spacy.load(model_name)
        except OSError:
            raise OSError(
                f"spaCy model '{model_name}' not found. "
                f"Please install it using: python -m spacy download {model_name}"
            )

        self.skill_normalizer = SkillNormalizer()
        self.proficiency_detector = ProficiencyDetector()

    def extract_entities(self, text: str) -> Dict[str, List[str]]:
        """
        Extract named entities from text using spaCy.

        Args:
            text: The text to process

        Returns:
            Dictionary mapping entity types to lists of extracted entities
            (e.g., {'PERSON': [...], 'ORG': [...], 'GPE': [...], 'DATE': [...]})
        """
        if not text or not text.strip():
            return {}

        doc = self.nlp(text)
        entities: Dict[str, List[str]] = {}

        # Extract entities of interest: PERSON, ORG, GPE, DATE
        target_labels = {'PERSON', 'ORG', 'GPE', 'DATE'}

        for ent in doc.ents:
            if ent.label_ in target_labels:
                if ent.label_ not in entities:
                    entities[ent.label_] = []
                # Add entity text if not already present
                entity_text = ent.text.strip()
                if entity_text and entity_text not in entities[ent.label_]:
                    entities[ent.label_].append(entity_text)

        return entities

    def extract_skills(self, text: str) -> List[str]:
        """
        Extract skills from text using enhanced pattern matching and skills database.

        Args:
            text: The text to process

        Returns:
            List of skills found in the text (not normalized)
        """
        if not text or not text.strip():
            return []

        skills_found = []
        text_lower = text.lower()

        # Get all known skill variations from the normalizer
        all_variations = list(
            self.skill_normalizer.variation_to_canonical.keys())

        # Sort by length (descending) to match longer phrases first
        all_variations.sort(key=len, reverse=True)

        # Track positions to avoid overlapping matches
        matched_positions = set()

        for variation in all_variations:
            # Handle special characters in skill names
            escaped_variation = re.escape(variation)

            # Create multiple patterns for better matching
            patterns = [
                # Standard word boundary match
                r'\b' + escaped_variation + r'\b',
                # Match with common separators (slash, comma, etc.)
                r'(?:^|[\s,/\(\)\[\]\{\}])' +
                escaped_variation + r'(?:$|[\s,/\(\)\[\]\{\}])',
                # Match in bullet points or lists
                r'(?:^|[\s•\-\*])' + escaped_variation + r'(?:$|[\s,\.\;\:])',
            ]

            for pattern in patterns:
                try:
                    for match in re.finditer(pattern, text_lower, re.MULTILINE):
                        # Get the actual skill text (strip surrounding chars)
                        matched_text = match.group().strip(' ,/()[]{}•-*.:;')
                        start = text_lower.find(matched_text, match.start())
                        end = start + len(matched_text)

                        # Check if this position overlaps with existing matches
                        overlap = False
                        for pos, pos_end in matched_positions:
                            if (start < pos_end and end > pos) or (pos < end and pos_end > start):
                                overlap = True
                                break

                        if not overlap and matched_text:
                            skills_found.append(matched_text)
                            matched_positions.add((start, end))
                            break  # Found with this pattern, move to next variation
                except re.error:
                    # Skip if regex pattern is invalid
                    continue

        return skills_found

    def normalize_skills(self, skills: List[str]) -> List[str]:
        """
        Normalize skill variations to their canonical forms.

        Args:
            skills: List of skill names or variations

        Returns:
            List of normalized canonical skill names (duplicates removed)
        """
        return self.skill_normalizer.normalize_list(skills)

    def extract_keywords(self, text: str, top_n: int = 20) -> List[str]:
        """
        Extract top N keywords from text using noun phrases and named entities.

        Args:
            text: The text to process
            top_n: Number of top keywords to return (default: 20)

        Returns:
            List of top N keywords/phrases ordered by frequency
        """
        if not text or not text.strip():
            return []

        doc = self.nlp(text)
        keywords = []

        # Extract noun phrases (noun chunks)
        for chunk in doc.noun_chunks:
            # Clean and normalize the chunk
            chunk_text = chunk.text.strip().lower()
            # Filter out very short chunks and common stop words
            if len(chunk_text) > 2 and not chunk.root.is_stop:
                keywords.append(chunk_text)

        # Extract named entities as keywords (excluding dates and numbers)
        for ent in doc.ents:
            if ent.label_ not in ['DATE', 'TIME', 'PERCENT', 'MONEY', 'QUANTITY', 'ORDINAL', 'CARDINAL']:
                entity_text = ent.text.strip().lower()
                if entity_text and len(entity_text) > 2:
                    keywords.append(entity_text)

        # Extract important single tokens (nouns, proper nouns, adjectives for technical terms)
        for token in doc:
            if token.pos_ in ['NOUN', 'PROPN'] and not token.is_stop and len(token.text) > 2:
                keywords.append(token.text.lower())
            # Include important adjectives that might be technical terms
            elif token.pos_ == 'ADJ' and not token.is_stop and len(token.text) > 3:
                # Check if it's likely a technical term (contains numbers or is capitalized in original)
                if any(char.isdigit() for char in token.text) or token.text[0].isupper():
                    keywords.append(token.text.lower())

        # Count frequency and get top N
        if not keywords:
            return []

        keyword_counts = Counter(keywords)
        top_keywords = [kw for kw, count in keyword_counts.most_common(top_n)]

        return top_keywords

    def extract_skills_with_context(self, text: str) -> List[str]:
        """
        Extract skills using both database matching and contextual analysis.
        This method looks for skills in common sections and patterns.

        Args:
            text: The text to process

        Returns:
            List of skills found (not normalized)
        """
        if not text or not text.strip():
            return []

        # First, get skills from the standard extraction
        skills_found = self.extract_skills(text)

        # Look for skills in common sections
        text_lower = text.lower()

        # Common skill section headers
        skill_section_patterns = [
            r'(?:technical\s+)?skills?\s*:?\s*([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'technologies?\s*:?\s*([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'tools?\s*:?\s*([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'programming\s+languages?\s*:?\s*([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'frameworks?\s*:?\s*([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'expertise\s*:?\s*([^\n]+(?:\n(?!\n)[^\n]+)*)',
            r'proficient\s+(?:in|with)\s*:?\s*([^\n]+)',
            r'experience\s+(?:in|with)\s*:?\s*([^\n]+)',
        ]

        skill_sections = []
        for pattern in skill_section_patterns:
            matches = re.finditer(pattern, text_lower,
                                  re.MULTILINE | re.IGNORECASE)
            for match in matches:
                skill_sections.append(match.group(1))

        # Extract skills from these sections more aggressively
        for section in skill_sections:
            # Split by common separators
            items = re.split(r'[,;•\|\n\t]', section)
            for item in items:
                item = item.strip()
                if item and len(item) > 1:
                    # Check if this item is a known skill
                    if self.skill_normalizer.is_known_skill(item):
                        skills_found.append(item)
                    else:
                        # Check each word in the item
                        words = item.split()
                        for word in words:
                            word = word.strip('()[]{}.,;:!?')
                            if word and self.skill_normalizer.is_known_skill(word):
                                skills_found.append(word)

        # Remove duplicates while preserving order
        seen = set()
        unique_skills = []
        for skill in skills_found:
            skill_lower = skill.lower()
            if skill_lower not in seen:
                seen.add(skill_lower)
                unique_skills.append(skill)

        return unique_skills

    def extract_experience_years(self, text: str) -> int:
        """
        Extract years of experience from text using regex patterns.

        Args:
            text: The text to process

        Returns:
            Number of years of experience if found, None otherwise
        """
        if not text or not text.strip():
            return None

        # Common patterns for experience mentions
        patterns = [
            r'(\d+)\+?\s*(?:years?|yrs?)(?:\s+of)?\s+(?:experience|exp)',
            r'(?:experience|exp)(?:\s+of)?\s+(\d+)\+?\s*(?:years?|yrs?)',
            r'(\d+)\+?\s*(?:years?|yrs?)\s+(?:in|of|with)',
            r'(?:over|more than|at least)\s+(\d+)\s*(?:years?|yrs?)',
        ]

        text_lower = text.lower()
        years_found = []

        for pattern in patterns:
            matches = re.finditer(pattern, text_lower)
            for match in matches:
                try:
                    years = int(match.group(1))
                    if 0 <= years <= 50:  # Sanity check
                        years_found.append(years)
                except (ValueError, IndexError):
                    continue

        # Return the maximum years found (most likely to be total experience)
        return max(years_found) if years_found else None

    def detect_skill_proficiencies(self, text: str, skills: List[str]) -> Dict[str, str]:
        """
        Detect proficiency levels for each skill found in the resume.

        Args:
            text: The resume text
            skills: List of skills to analyze

        Returns:
            Dictionary mapping skill names to proficiency levels
            (e.g., {'Python': 'expert', 'JavaScript': 'intermediate'})
        """
        if not text or not skills:
            return {}

        import time
        import logging

        logger = logging.getLogger(__name__)
        start_time = time.time()

        skill_proficiencies = {}
        expert_count = 0
        intermediate_count = 0
        beginner_count = 0

        for skill in skills:
            proficiency = self.proficiency_detector.detect_proficiency(
                text, skill)
            skill_proficiencies[skill] = proficiency

            # Count proficiency levels
            if proficiency == 'expert':
                expert_count += 1
            elif proficiency == 'beginner':
                beginner_count += 1
            else:
                intermediate_count += 1

        elapsed_time = time.time() - start_time

        # Log proficiency detection summary
        logger.info(
            f"Proficiency detection completed in {elapsed_time:.3f}s for {len(skills)} skills. "
            f"Distribution: {expert_count} expert, {intermediate_count} intermediate, {beginner_count} beginner"
        )

        return skill_proficiencies
