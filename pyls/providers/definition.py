# Copyright 2017 Palantir Technologies, Inc.
import logging
from .base import JediProvider

log = logging.getLogger(__name__)


class JediDefinitionsProvider(JediProvider):
    """ Returns the position of the definitions of something under the cursor """

    def run(self, doc_uri, position):
        """Find definitions of the symbol under the cursor"""
        script = self.get_script(doc_uri, position)
        if not script:
            return []
        
        try:
            definitions = script.goto_definitions()
            results = []
            
            for definition in definitions:
                if definition.module_path:
                    # Convert file path to URI
                    def_uri = 'file://' + str(definition.module_path)
                    
                    # Create range object (0-indexed for LSP)
                    def_range = {
                        'start': {
                            'line': definition.line - 1 if definition.line else 0,
                            'character': definition.column if definition.column else 0
                        },
                        'end': {
                            'line': definition.line - 1 if definition.line else 0,
                            'character': definition.column if definition.column else 0
                        }
                    }
                    
                    results.append({
                        'uri': def_uri,
                        'range': def_range
                    })
            
            return results
            
        except Exception as e:
            log.exception("Error finding definitions: %s", e)
            return []
