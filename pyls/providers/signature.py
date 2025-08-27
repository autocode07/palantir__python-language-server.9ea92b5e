# Copyright 2017 Palantir Technologies, Inc.
import logging
from .base import JediProvider

log = logging.getLogger(__name__)


class JediSignatureProvider(JediProvider):
    """ Displays the signature help when filling out method params. """

    def run(self, doc_uri, position):
        """Get signature help for the given document position."""
        script = self.get_script(doc_uri, position)
        if not script:
            return None
            
        try:
            signatures = script.get_signatures()
            if not signatures:
                return None
                
            signature_info = []
            for signature in signatures:
                sig_data = {
                    'label': signature.to_string(),
                    'documentation': signature.docstring() if signature.docstring() else None,
                    'parameters': []
                }
                
                for param in signature.params:
                    param_info = {
                        'label': param.to_string(),
                        'documentation': param.docstring() if param.docstring() else None
                    }
                    sig_data['parameters'].append(param_info)
                    
                signature_info.append(sig_data)
                
            return {
                'signatures': signature_info,
                'activeSignature': 0,
                'activeParameter': max(0, signature.index if signatures and hasattr(signatures[0], 'index') else 0)
            }
            
        except Exception as e:
            log.exception("Error getting signatures: %s", e)
            return None
