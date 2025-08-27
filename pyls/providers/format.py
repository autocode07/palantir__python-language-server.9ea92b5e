# Copyright 2017 Palantir Technologies, Inc.
import logging
from .base import BaseProvider
from yapf.yapflib.yapf_api import FormatCode

log = logging.getLogger(__name__)


class YapfFormatter(BaseProvider):

    def run(self, doc_uri, range=None):
        """TODO: Implement this function"""
        try:
            # Get the document content
            document = self.workspace.get_document(doc_uri)
            source = document.source
        
            # If a range is specified, extract only that portion
            if range:
                lines = source.splitlines(True)
                start_line = range['start']['line']
                end_line = range['end']['line']
                source_to_format = ''.join(lines[start_line:end_line + 1])
            else:
                source_to_format = source
        
            # Format the code using YAPF
            formatted_code, changed = FormatCode(source_to_format)
        
            if not changed:
                return []
        
            # If range was specified, we need to return the changes for that range
            if range:
                return [{
                    'range': range,
                    'newText': formatted_code
                }]
            else:
                # Return the entire document replacement
                return [{
                    'range': {
                        'start': {'line': 0, 'character': 0},
                        'end': {'line': len(source.splitlines()), 'character': 0}
                    },
                    'newText': formatted_code
                }]
            
        except Exception as e:
            log.error("Error formatting with YAPF: %s", e)
            return []
