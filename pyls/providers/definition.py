# Copyright 2017 Palantir Technologies, Inc.
import logging
from .base import JediProvider

log = logging.getLogger(__name__)


class JediDefinitionsProvider(JediProvider):
    """ Returns the position of the definitions of something under the cursor """

    def run(self, doc_uri, position):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        script = self.jedi_script(document, position)
    
        definitions = script.goto_definitions()
    
        return [
            {
                'uri': self.uri_for_path(definition.module_path) if definition.module_path else doc_uri,
                'range': {
                    'start': {'line': definition.line - 1, 'character': definition.column},
                    'end': {'line': definition.line - 1, 'character': definition.column}
                }
            }
            for definition in definitions
            if definition.line is not None
        ]
