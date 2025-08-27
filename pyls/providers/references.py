# Copyright 2017 Palantir Technologies, Inc.
import logging
from .base import JediProvider

log = logging.getLogger(__name__)


class JediReferencesProvider(JediProvider):
    """ Returns the references to whatever is under the cursor, if it's known """

    def run(self, doc_uri, position, exclude_declaration=False):
        """Find references to the symbol at the given position"""
        try:
            script = self.get_script(doc_uri, position)
            if not script:
                return []
            
            references = script.get_references()
            
            result = []
            for ref in references:
                # Skip the declaration if exclude_declaration is True
                if exclude_declaration and ref.is_definition():
                    continue
                    
                # Convert Jedi reference to LSP format
                location = {
                    'uri': self.get_file_uri(ref.module_path),
                    'range': {
                        'start': {
                            'line': ref.line - 1,  # Convert to 0-based indexing
                            'character': ref.column
                        },
                        'end': {
                            'line': ref.line - 1,
                            'character': ref.column + len(ref.name)
                        }
                    }
                }
                result.append(location)
                
            return result
            
        except Exception as e:
            log.exception("Error finding references for %s:%s", doc_uri, position)
            return []
