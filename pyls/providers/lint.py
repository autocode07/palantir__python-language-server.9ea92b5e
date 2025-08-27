# Copyright 2017 Palantir Technologies, Inc.
from configparser import RawConfigParser
import logging
import pycodestyle
from pyflakes import api as pyflakes_api
from .base import BaseProvider

log = logging.getLogger(__name__)


class PyCodeStyleDiagnosticReport(pycodestyle.BaseReport):

    def __init__(self, options=None, **kwargs):
        self.diagnostics = []
        super(PyCodeStyleDiagnosticReport, self).__init__(options=options, **kwargs)

    def error(self, lineno, offset, text, check):
        # PyCodeStyle will sometimes give you an error the line after the end of the file
        #   e.g. no newline at end of file
        # In that case, the end offset should just be some number ~100
        # (because why not? There's nothing to underline anyways)
        log.info("Got pycodestyle error at %d:%d %s", lineno, offset, text)
        range = {
            'start': {'line': lineno - 1, 'character': offset},
            'end': {
                # FIXME: It's a little naiive to mark until the end of the line, can we not easily do better?
                'line': lineno - 1, 'character': 100 if lineno > len(self.lines) else len(self.lines[lineno - 1])
            },
        }
        code, _message = text.split(" ", 1)
        severity = self._get_severity(code)

        self.diagnostics.append({
            'source': 'pycodestyle',
            'range': range,
            'message': text,
            'code': code,
            'severity': severity
        })

    def _get_severity(self, code):
        """ VSCode Severity Mapping
        ERROR: 1,
        WARNING: 2,
        INFO: 3,
        HINT: 4
        """
        if code[0] == 'E':
            return 1
        elif code[0] == 'W':
            return 2


class PyCodeStyleLinter(BaseProvider):
    """ Provide linting diagnostics based on the results of pycodestyle (formerly pep8).

    pycodestyle is written in a way that's really hard to plug into...
    Maybe we should just parse stdout of a subprocess call to pycodestyle?! Seriously...
    """
    CONFIG_FILES = ['tox.ini', 'pep8.cfg', 'setup.cfg', 'pycodestyle.cfg']

    def get_config(self, document):
        """ Parse the pep8/pycodestyle config options. """
        config = RawConfigParser()
        project_path = self.workspace.project_path(document.uri)
        
        # Try to find and parse config files
        config_files = []
        for config_file in self.CONFIG_FILES:
            config_path = project_path / config_file
            if config_path.exists():
                config_files.append(str(config_path))
        
        if config_files:
            config.read(config_files)
        
        # Extract pycodestyle-specific options
        options = {}
        sections_to_check = ['pycodestyle', 'pep8', 'flake8']
        
        for section in sections_to_check:
            if config.has_section(section):
                for option in config.options(section):
                    options[option.replace('-', '_')] = config.get(section, option)
        
        return options

    def run(self, doc_uri):
        """Run pycodestyle linting on the document and return diagnostics."""
        document = self.workspace.get_document(doc_uri)
        
        # Get configuration options
        config_options = self.get_config(document)
        
        # Create pycodestyle checker with our custom report
        report = PyCodeStyleDiagnosticReport()
        checker = pycodestyle.Checker(
            filename=doc_uri,
            lines=document.lines,
            options=pycodestyle.StyleGuide(**config_options).options,
            report=report
        )
        
        # Run the check
        checker.check_all()
        
        return report.diagnostics


class PyflakesDiagnosticReport(object):

    def __init__(self, lines):
        self.lines = lines
        self.diagnostics = []

    def unexpectedError(self, filename, msg):  # pragma: no cover
        pass

    def syntaxError(self, filename, msg, lineno, offset, text):
        range = {
            'start': {'line': lineno - 1, 'character': offset},
            'end': {'line': lineno - 1, 'character': offset + len(text)},
        }
        self.diagnostics.append({
            'source': 'pyflakes',
            'range': range,
            'message': msg
        })

    def flake(self, message):
        """ Get message like <filename>:<lineno>: <msg> """
        range = {
            'start': {'line': message.lineno - 1, 'character': message.col},
            'end': {'line': message.lineno - 1, 'character': len(self.lines[message.lineno - 1])},
        }
        self.diagnostics.append({
            'source': 'pyflakes',
            'range': range,
            'message': message.message % message.message_args
        })


class PyflakesLinter(BaseProvider):

    def run(self, doc_uri):
        document = self.workspace.get_document(doc_uri)
        reporter = PyflakesDiagnosticReport(document.lines)
        pyflakes_api.check(document.source, doc_uri, reporter=reporter)
        return reporter.diagnostics
