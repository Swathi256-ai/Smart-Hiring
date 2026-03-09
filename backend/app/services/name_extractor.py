import re
from typing import List

try:
    import spacy  # type: ignore
except Exception:
    spacy = None  # Fail gracefully when spaCy or its deps are missing

class NameExtractor:
    """Service to extract candidate names from text"""
    
    def __init__(self):
        # Try to load spaCy model, fallback to regex if not available
        self.nlp = None
        self.use_nlp = False

        if spacy is None:
            return

        try:
            self.nlp = spacy.load("en_core_web_sm")
            self.use_nlp = True
        except Exception:
            self.nlp = None
            self.use_nlp = False
    
    def extract_names_regex(self, text: str) -> List[str]:
        """Extract names using regex patterns"""
        names = []
        
        # Common patterns for candidate names - prioritize explicit name fields
        patterns = [
            # Pattern 1: "Candidate Name: Priya Sharma" or "Name: Priya Sharma"
            r'(?:Candidate\s+Name|Name|Full\s+Name|Applicant\s+Name)[\s:]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
            # Pattern 2: Standalone name line (two capitalized words)
            r'^([A-Z][a-z]+\s+[A-Z][a-z]+(?:\s+[A-Z][a-z]+)?)$',
            # Pattern 3: Name followed by metadata keywords
            r'([A-Z][a-z]+\s+[A-Z][a-z]+)(?:\s+Experience|\s+Source|\s+Email|\s+Phone)',
        ]
        
        lines = text.split('\n')
        
        # First pass: Extract names using explicit patterns
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Try each pattern
            for pattern in patterns:
                matches = re.finditer(pattern, line, re.IGNORECASE)
                for match in matches:
                    name = match.group(1) if match.groups() else match.group(0)
                    if name:
                        # Clean the name (remove extra whitespace)
                        name = ' '.join(name.split())
                        if self._is_valid_name(name):
                            names.append(name)
        
        # Second pass: Extract names that appear after "Source:" blocks
        # Handle case like: "Source: Naukri\nCandidate Name: Priya Sharma"
        text_blocks = re.split(r'Source:\s*[^\n]+', text, flags=re.IGNORECASE)
        for block in text_blocks:
            # Look for name patterns in each block
            name_matches = re.findall(
                r'(?:Candidate\s+Name|Name)[\s:]+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)',
                block,
                re.IGNORECASE
            )
            for name in name_matches:
                name = ' '.join(name.split())
                if self._is_valid_name(name):
                    names.append(name)
        
        # Third pass: Extract standalone names (lines with just two capitalized words)
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Skip lines that are clearly metadata
            skip_patterns = [
                r'^Source:',
                r'^Experience:',
                r'^Download',
                r'^Timestamp',
                r'^Email:',
                r'^Phone:',
                r'^Job Title:',
            ]
            
            if any(re.match(pattern, line, re.IGNORECASE) for pattern in skip_patterns):
                continue
            
            # Match lines that are just capitalized words (likely names)
            name_match = re.match(r'^([A-Z][a-z]+(?:\s+[A-Z][a-z]+)+)$', line)
            if name_match:
                potential_name = name_match.group(1)
                # Additional validation: should not be common metadata words
                if self._is_valid_name(potential_name):
                    names.append(potential_name)
        
        # Remove duplicates while preserving order
        seen = set()
        unique_names = []
        for name in names:
            name_lower = name.lower()
            if name_lower not in seen:
                seen.add(name_lower)
                unique_names.append(name)
        
        return unique_names
    
    def extract_names_nlp(self, text: str) -> List[str]:
        """Extract names using spaCy NLP"""
        if not self.use_nlp:
            return self.extract_names_regex(text)
        
        try:
            doc = self.nlp(text)
            names = []
            
            for ent in doc.ents:
                if ent.label_ == "PERSON":
                    name = ent.text.strip()
                    if self._is_valid_name(name):
                        names.append(name)
            
            return list(set(names))
        except Exception:
            return self.extract_names_regex(text)
    
    def _is_valid_name(self, name: str) -> bool:
        """Validate if a string is likely a person's name"""
        if not name or len(name) < 3:
            return False
        
        # Should contain at least one space (first and last name)
        if ' ' not in name:
            return False
        
        # Should not contain numbers
        if any(char.isdigit() for char in name):
            return False
        
        # Should not be too long (likely not a name)
        if len(name) > 50:
            return False
        
        # Should not contain special characters except hyphens and apostrophes
        if not re.match(r'^[A-Za-z\s\-\']+$', name):
            return False
        
        # Each word should start with capital letter
        words = name.split()
        if len(words) < 2:
            return False
        
        # Common invalid patterns
        invalid_patterns = ['Source', 'Experience', 'Years', 'Download', 
                          'Resume', 'CV', 'Email', 'Phone', 'Address']
        if any(pattern.lower() in name.lower() for pattern in invalid_patterns):
            return False
        
        return True
    
    def extract_names(self, text: str, use_nlp: bool = False) -> List[str]:
        """Main method to extract names from text"""
        if use_nlp and self.use_nlp:
            names = self.extract_names_nlp(text)
        else:
            names = self.extract_names_regex(text)
        
        # Clean and deduplicate names
        cleaned_names = []
        for name in names:
            # Normalize name format
            name = self._normalize_name(name)
            if name and name not in cleaned_names:
                cleaned_names.append(name)
        
        return cleaned_names
    
    def _normalize_name(self, name: str) -> str:
        """Normalize name format (e.g., "Doe, John" -> "John Doe")"""
        # Handle "Last, First" format
        if ',' in name:
            parts = [part.strip() for part in name.split(',')]
            if len(parts) == 2:
                return f"{parts[1]} {parts[0]}"
        
        # Capitalize properly
        words = name.split()
        normalized = ' '.join(word.capitalize() for word in words)
        return normalized

