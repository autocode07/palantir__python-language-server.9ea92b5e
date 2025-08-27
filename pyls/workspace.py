# Copyright 2017 Palantir Technologies, Inc.
import os
import re
from urllib.parse import urlparse, urlunparse

# TODO: this is not the best e.g. we capture numbers
RE_START_WORD = re.compile('[A-Za-z_0-9]*$')
RE_END_WORD = re.compile('^[A-Za-z_0-9]*')


class Workspace(object):

    def __init__(self, root):
        self._url_parsed = urlparse(root)
        self.root = self._url_parsed.path
        self._docs = {}

    def is_local(self):
        return (self._url_parsed.scheme == '' or self._url_parsed.scheme == 'file') and os.path.exists(self.root)

    def get_document(self, doc_uri):
        self._check_in_workspace(doc_uri)
        return self._docs[doc_uri]

    def put_document(self, doc_uri, content):
        self._check_in_workspace(doc_uri)
        self._docs[doc_uri] = Document(doc_uri, content)

    def rm_document(self, doc_uri):
        self._docs.pop(doc_uri)

    def find_config_files(self, document, names):
        """ Find config files matching the given names relative to the given
        document looking in parent directories until one is found """
        curdir = os.path.dirname(document.path)

        while curdir != os.path.dirname(self.root) and curdir != '/':
            existing = list(filter(os.path.exists, [os.path.join(curdir, n) for n in names]))
            if existing:
                return existing
            curdir = os.path.dirname(curdir)

    def get_uri_like(self, doc_uri, path):
        # Little bit hacky, but what' you gonna do
        parts = list(urlparse(doc_uri))
        parts[2] = path
        return urlunparse(parts)

    def _check_in_workspace(self, doc_uri):
        doc_path = urlparse(doc_uri).path
        if not os.path.commonprefix((self.root, doc_path)):
            raise ValueError("Document %s not in workspace %s" % (doc_uri, self.root))


class Document(object):

    def __init__(self, uri, source):
        """TODO: Implement this function"""
        self.uri = uri
        self.source = source
        self.path = urlparse(uri).path

    @property
    def lines(self):
        """TODO: Implement this function"""
        return self.source.splitlines(True)

    def word_at_position(self, position):
        """ Get the word under the cursor returning the start and end positions """
        """TODO: Implement this function"""
        line_num = position['line']
        char_num = position['character']
        
        if line_num >= len(self.lines):
            return {'start': position, 'end': position}
            
        line = self.lines[line_num]
        
        if char_num >= len(line):
            return {'start': position, 'end': position}
        
        # Find start of word by searching backwards
        start_char = char_num
        line_before_cursor = line[:char_num]
        match = RE_START_WORD.search(line_before_cursor)
        if match:
            start_char = match.start()
        
        # Find end of word by searching forwards
        end_char = char_num
        line_after_cursor = line[char_num:]
        match = RE_END_WORD.match(line_after_cursor)
        if match:
            end_char = char_num + match.end()
        
        return {
            'start': {'line': line_num, 'character': start_char},
            'end': {'line': line_num, 'character': end_char}
        }
