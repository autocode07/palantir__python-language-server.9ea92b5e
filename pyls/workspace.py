# Copyright 2017 Palantir Technologies, Inc.
import os
import re
from urllib.parse import urlparse, urlunparse

# TODO: this is not the best e.g. we capture numbers
RE_START_WORD = re.compile('[A-Za-z_0-9]*$')
RE_END_WORD = re.compile('^[A-Za-z_0-9]*')


class Workspace(object):

    def __init__(self, root):
        """TODO: Implement this function"""
        self.root = os.path.abspath(root)

    def is_local(self):
        """TODO: Implement this function"""
        return True

    def get_document(self, doc_uri):
        """TODO: Implement this function"""
        self._check_in_workspace(doc_uri)
        parsed = urlparse(doc_uri)
        file_path = parsed.path
        
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        return Document(doc_uri, content)

    def put_document(self, doc_uri, content):
        """TODO: Implement this function"""
        self._check_in_workspace(doc_uri)
        parsed = urlparse(doc_uri)
        file_path = parsed.path
        
        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(file_path), exist_ok=True)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)

    def rm_document(self, doc_uri):
        """TODO: Implement this function"""
        self._check_in_workspace(doc_uri)
        parsed = urlparse(doc_uri)
        file_path = parsed.path
        
        if os.path.exists(file_path):
            os.remove(file_path)

    def find_config_files(self, document, names):
        """ Find config files matching the given names relative to the given
        document looking in parent directories until one is found """
        """TODO: Implement this function"""
        current_dir = os.path.dirname(document.path)
        
        while True:
            for name in names:
                config_path = os.path.join(current_dir, name)
                if os.path.exists(config_path):
                    return [config_path]
            
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir or not current_dir.startswith(self.root):
                break
            current_dir = parent_dir
        
        return []

    def get_uri_like(self, doc_uri, path):
        """TODO: Implement this function"""
        parsed = urlparse(doc_uri)
        doc_dir = os.path.dirname(parsed.path)
        new_path = os.path.join(doc_dir, path)
        
        return urlunparse((parsed.scheme, parsed.netloc, new_path, 
                          parsed.params, parsed.query, parsed.fragment))

    def _check_in_workspace(self, doc_uri):
        """TODO: Implement this function"""
        parsed = urlparse(doc_uri)
        file_path = os.path.abspath(parsed.path)
        
        if not file_path.startswith(self.root):
            raise ValueError(f"Document {doc_uri} is not in workspace {self.root}")


class Document(object):

    def __init__(self, uri, source):
        self.uri = uri
        self.path = urlparse(self.uri).path
        self.filename = os.path.basename(self.path)
        self.source = source

    @property
    def lines(self):
        return self.source.splitlines(True)

    def word_at_position(self, position):
        """ Get the word under the cursor returning the start and end positions """
        line = self.lines[position['line']]
        i = position['character']
        # Split word in two
        start = line[:i]
        end = line[i:]

        # Take end of start and start of end to find word
        # These are guaranteed to match, even if they match the empty string
        m_start = RE_START_WORD.findall(start)
        m_end = RE_END_WORD.findall(end)

        return m_start[0] + m_end[-1]
