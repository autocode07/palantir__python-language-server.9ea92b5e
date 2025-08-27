# Copyright 2017 Palantir Technologies, Inc.
import logging
from .base import BaseProvider
from yapf.yapflib.yapf_api import FormatCode

log = logging.getLogger(__name__)


class YapfFormatter(BaseProvider):

    def run(self, doc_uri, range=None):
        """Format Python code using YAPF formatter"""
        try:
            # Read the file content
            with open(doc_uri, 'r', encoding='utf-8') as f:
                source_code = f.read()
            
            # Format the code using YAPF
            formatted_code, changed = FormatCode(source_code)
            
            if changed:
                return formatted_code
            else:
                return source_code
                
        except Exception as e:
            log.error(f"Error formatting {doc_uri}: {e}")
            # Return original content if formatting fails
            try:
                with open(doc_uri, 'r', encoding='utf-8') as f:
                    return f.read()
            except:
                return ""
