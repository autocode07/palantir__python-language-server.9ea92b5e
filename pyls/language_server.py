# Copyright 2017 Palantir Technologies, Inc.
import logging
import socketserver
from .jsonrpc import JSONRPCServer
from .workspace import Workspace

log = logging.getLogger(__name__)


def start_tcp_lang_server(bind_addr, port, handler_class):
    if not issubclass(handler_class, LanguageServer):
        raise ValueError("Handler class must be a subclass of LanguageServer")
    server = socketserver.ThreadingTCPServer((bind_addr, port), handler_class)
    try:
        log.info("Serving %s on (%s, %s)", handler_class.__name__, bind_addr, port)
        server.serve_forever()
    except KeyboardInterrupt:
        server.shutdown()
    finally:
        log.info("Shutting down")
        server.server_close()


def start_io_lang_server(rfile, wfile, handler_class):
    if not issubclass(handler_class, LanguageServer):
        raise ValueError("Handler class must be a subclass of LanguageServer")
    log.info("Starting %s IO language server", handler_class.__name__)
    server = handler_class(rfile, wfile)
    server.handle()


class LanguageServer(JSONRPCServer):
    """ Implementation of the Microsoft VSCode Language Server Protocol
    https://github.com/Microsoft/language-server-protocol/blob/master/versions/protocol-1-x.md
    """
    process_id = None
    workspace = None
    init_opts = None
    M_PUBLISH_DIAGNOSTICS = 'textDocument/publishDiagnostics'

    def capabilities(self):
        """Return the capabilities of this language server"""
        return {
            'textDocumentSync': 1,  # Full document sync
            'completionProvider': {
                'resolveProvider': False,
                'triggerCharacters': ['.']
            },
            'hoverProvider': True,
            'definitionProvider': True,
            'referencesProvider': True,
            'documentSymbolProvider': True,
            'workspaceSymbolProvider': True,
            'codeActionProvider': True,
            'documentFormattingProvider': True,
            'documentRangeFormattingProvider': True,
            'renameProvider': True
        }

    def publish_diagnostics(self, uri, diagnostics):
        """Publish diagnostics to the client"""
        self.send_notification(self.M_PUBLISH_DIAGNOSTICS, {
            'uri': uri,
            'diagnostics': diagnostics
        })

    def m_initialize(self, **kwargs):
        """Handle initialize request from client"""
        params = kwargs.get('params', {})
        
        # Store process ID and initialization options
        self.process_id = params.get('processId')
        self.init_opts = params.get('initializationOptions')
        
        # Initialize workspace
        root_uri = params.get('rootUri')
        root_path = params.get('rootPath')
        workspace_folders = params.get('workspaceFolders', [])
        
        if root_uri:
            self.workspace = Workspace(root_uri)
        elif root_path:
            self.workspace = Workspace(root_path)
        elif workspace_folders:
            # Use first workspace folder if available
            self.workspace = Workspace(workspace_folders[0]['uri'])
        else:
            self.workspace = Workspace(None)
        
        # Return initialization result
        return {
            'capabilities': self.capabilities()
        }

    def m___cancel_request(self, **kwargs):
        """Handle request cancellation"""
        params = kwargs.get('params', {})
        request_id = params.get('id')
        log.info("Request cancelled: %s", request_id)
        # Basic implementation - in a full implementation, 
        # you'd want to actually cancel the specified request
        return None

    def m_shutdown(self, **kwargs):
        """Handle shutdown request"""
        log.info("Language server shutdown requested")
        # Perform any necessary cleanup here
        if self.workspace:
            # Clean up workspace resources if needed
            pass
        return None

    def m_exit(self, **kwargs):
        """Handle exit notification"""
        log.info("Language server exiting")
        # Exit the process
        import sys
        sys.exit(0)
