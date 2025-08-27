# Copyright 2017 Palantir Technologies, Inc.
import logging
from .language_server import LanguageServer

from .providers.completion import JediCompletionProvider
from .providers.definition import JediDefinitionsProvider
from .providers.format import YapfFormatter
from .providers.lint import PyCodeStyleLinter, PyflakesLinter
from .providers.hover import JediDocStringHoverProvider
from .providers.references import JediReferencesProvider
from .providers.signature import JediSignatureProvider
from .providers.symbols import JediDocumentSymbolsProvider
from .vscode import TextDocumentSyncKind

log = logging.getLogger(__name__)


class PythonLanguageServer(LanguageServer):
    COMPLETION = JediCompletionProvider
    DEFINITIONS = JediDefinitionsProvider
    DOCUMENT_FORMATTER = YapfFormatter
    DOCUMENT_SYMBOLS = JediDocumentSymbolsProvider
    HOVER = JediDocStringHoverProvider
    LINTERS = [PyCodeStyleLinter, PyflakesLinter]
    RANGE_FORMATTER = YapfFormatter
    REFERENCES = JediReferencesProvider
    SIGNATURE = JediSignatureProvider

    def __init__(self, *args, **kwargs):
        """TODO: Implement this function"""
        super().__init__(*args, **kwargs)

    def capabilities(self):
        """TODO: Implement this function"""
        return {
            'textDocumentSync': TextDocumentSyncKind.FULL,
            'completionProvider': {
                'resolveProvider': False,
                'triggerCharacters': ['.']
            },
            'definitionProvider': True,
            'hoverProvider': True,
            'documentSymbolProvider': True,
            'documentFormattingProvider': True,
            'documentRangeFormattingProvider': True,
            'referencesProvider': True,
            'signatureHelpProvider': {
                'triggerCharacters': ['(', ',']
            }
        }

    def completions(self, doc_uri, position):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        return self.COMPLETION().completions(document, position)

    def definitions(self, doc_uri, position):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        return self.DEFINITIONS().definitions(document, position)

    def document_symbols(self, doc_uri):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        return self.DOCUMENT_SYMBOLS().document_symbols(document)

    def format_document(self, doc_uri):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        return self.DOCUMENT_FORMATTER().format_document(document)

    def format_range(self, doc_uri, range):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        return self.RANGE_FORMATTER().format_range(document, range)

    def hover(self, doc_uri, position):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        return self.HOVER().hover(document, position)

    def lint(self, doc_uri):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        diagnostics = []
        for linter_cls in self.LINTERS:
            linter = linter_cls()
            diagnostics.extend(linter.lint(document))
        return diagnostics

    def references(self, doc_uri, position, exclude_declaration):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        return self.REFERENCES().references(document, position, exclude_declaration)

    def signature_help(self, doc_uri, position):
        """TODO: Implement this function"""
        document = self.workspace.get_document(doc_uri)
        return self.SIGNATURE().signature_help(document, position)

    def m_text_document__did_close(self, textDocument=None, **kwargs):
        """TODO: Implement this function"""
        self.workspace.rm_document(textDocument['uri'])

    def m_text_document__did_open(self, textDocument=None, **kwargs):
        """TODO: Implement this function"""
        self.workspace.put_document(textDocument['uri'], textDocument['text'], textDocument.get('version'))
        self._publish_diagnostics(textDocument['uri'])

    def m_text_document__did_change(self, contentChanges=None, textDocument=None, **kwargs):
        """TODO: Implement this function"""
        for change in contentChanges:
            self.workspace.update_document(textDocument['uri'], change, textDocument.get('version'))
        self._publish_diagnostics(textDocument['uri'])

    def m_text_document__did_save(self, textDocument=None, **kwargs):
        """TODO: Implement this function"""
        self._publish_diagnostics(textDocument['uri'])

    def m_text_document__completion(self, textDocument=None, position=None, **kwargs):
        """TODO: Implement this function"""
        return self.completions(textDocument['uri'], position)

    def m_text_document__definition(self, textDocument=None, position=None, **kwarg):
        """TODO: Implement this function"""
        return self.definitions(textDocument['uri'], position)

    def m_text_document__hover(self, textDocument=None, position=None, **kwargs):
        """TODO: Implement this function"""
        return self.hover(textDocument['uri'], position)

    def m_text_document__document_symbol(self, textDocument=None, **kwargs):
        """TODO: Implement this function"""
        return self.document_symbols(textDocument['uri'])

    def m_text_document__formatting(self, textDocument=None, options=None, **kwargs):
        """TODO: Implement this function"""
        return self.format_document(textDocument['uri'])

    def m_text_document__range_formatting(self, textDocument=None, range=None, options=None, **kwargs):
        """TODO: Implement this function"""
        return self.format_range(textDocument['uri'], range)

    def m_text_document__references(self, textDocument=None, position=None, context=None, **kwargs):
        """TODO: Implement this function"""
        exclude_declaration = not context.get('includeDeclaration', True)
        return self.references(textDocument['uri'], position, exclude_declaration)

    def m_text_document__signature_help(self, textDocument=None, position=None, **kwargs):
        """TODO: Implement this function"""
        return self.signature_help(textDocument['uri'], position)

    def m_workspace__did_change_watched_files(self, **kwargs):
        """TODO: Implement this function"""
        pass

    def _publish_diagnostics(self, doc_uri):
        """Helper method to publish diagnostics for a document"""
        try:
            diagnostics = self.lint(doc_uri)
            self.publish_diagnostics(doc_uri, diagnostics)
        except Exception as e:
            log.exception("Error publishing diagnostics for %s: %s", doc_uri, e)
