# Copyright 2017 Palantir Technologies, Inc.
import logging
from .base import JediProvider

log = logging.getLogger(__name__)


class JediSignatureProvider(JediProvider):
    """ Displays the signature help when filling out method params. """

    def run(self, doc_uri, position):
        """TODO: Implement this function"""
        script = self.jedi_script(doc_uri, position)
        if script is None:
            return None
    
        signatures = script.get_signatures()
        if not signatures:
            return None
    
        return signatures
