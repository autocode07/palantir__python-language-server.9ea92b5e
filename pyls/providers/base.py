# Copyright 2017 Palantir Technologies, Inc.
import os
import jedi
import sys


class BaseProvider(object):

    def __init__(self, workspace):
        self.workspace = workspace

    def run(self, *args, **kwargs):
        raise NotImplementedError()  # pragma: no cover


class JediProvider(BaseProvider):

    def jedi_names(self, doc_uri):
        """TODO: Implement this function"""
        # Convert URI to file path
        if doc_uri.startswith('file://'):
            file_path = doc_uri[7:]  # Remove 'file://' prefix
        else:
            file_path = doc_uri
            
        # Read the file content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source = f.read()
        except (IOError, OSError):
            return []
            
        # Create Jedi script and get names
        try:
            script = jedi.Script(source=source, path=file_path)
            return script.get_names()
        except Exception:
            return []

    def jedi_script(self, doc_uri, position=None):
        """TODO: Implement this function"""
        # Convert URI to file path
        if doc_uri.startswith('file://'):
            file_path = doc_uri[7:]  # Remove 'file://' prefix
        else:
            file_path = doc_uri
            
        # Read the file content
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                source = f.read()
        except (IOError, OSError):
            return None
            
        # Create Jedi script
        try:
            if position is not None:
                # Position is typically (line, column) where line is 1-based
                line, column = position
                script = jedi.Script(source=source, path=file_path, line=line, column=column)
            else:
                script = jedi.Script(source=source, path=file_path)
            return script
        except Exception:
            return None
