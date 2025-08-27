# Copyright 2017 Palantir Technologies, Inc.
import json
import logging
import re
import socketserver

log = logging.getLogger(__name__)


class JSONRPCError(Exception):

    PARSE_ERROR = -32700
    INVALID_REQUEST = -32600
    METHOD_NOT_FOUND = -32601
    INVALID_PARAMS = -32602
    INTERNAL_ERROR = -32603
    SERVER_ERROR_START = -32099
    SERVER_ERROR_END = -32000

    def __init__(self, code, message, data=None):
        """ Init the JSONRPCError class

        :param self: the instance
        :param code: the error code
        :type code: integer
        """
        self.data = data or {}
        self.code = code
        self.message = message

    def to_rpc(self):
        return {
            'code': self.code,
            'message': self.message,
            'data': self.data
        }


class JSONRPCServer(socketserver.StreamRequestHandler, object):
    """ Read/Write JSON RPC messages """
    _msg_id = None

    def __init__(self, rfile, wfile):
        """TODO: Implement this function"""
        self.rfile = rfile
        self.wfile = wfile

    def shutdown(self):
        """TODO: Implement this function"""
        # Close the file handles if they exist and are not already closed
        try:
            if hasattr(self, 'rfile') and self.rfile:
                self.rfile.close()
        except:
            pass
        try:
            if hasattr(self, 'wfile') and self.wfile:
                self.wfile.close()
        except:
            pass

    def handle(self):
        """TODO: Implement this function"""
        # Main loop to handle incoming RPC calls
        while True:
            try:
                self._handle_rpc_call()
            except (BrokenPipeError, ConnectionResetError, EOFError):
                # Connection closed
                break
            except Exception as e:
                log.exception("Error handling RPC call: %s", e)
                break

    def handle_json(self, msg):
        """TODO: Implement this function"""
        try:
            # Parse the JSON message
            data = json.loads(msg)
            
            # Store message ID for responses
            self._msg_id = data.get('id')
            
            # Handle different types of JSON-RPC messages
            if 'method' in data:
                method_name = data['method']
                params = data.get('params', [])
                
                # Convert method name to Python method name
                python_method = _method_to_string(method_name)
                
                # Check if method exists on this object
                if hasattr(self, python_method):
                    method = getattr(self, python_method)
                    try:
                        # Call the method with parameters
                        if isinstance(params, list):
                            result = method(*params)
                        elif isinstance(params, dict):
                            result = method(**params)
                        else:
                            result = method(params)
                        
                        # Send response if this is a request (has ID)
                        if 'id' in data:
                            response = {
                                'jsonrpc': '2.0',
                                'id': data['id'],
                                'result': result
                            }
                            self._write_message(json.dumps(response))
                            
                    except Exception as e:
                        # Send error response
                        if 'id' in data:
                            error_response = {
                                'jsonrpc': '2.0',
                                'id': data['id'],
                                'error': {
                                    'code': JSONRPCError.INTERNAL_ERROR,
                                    'message': str(e)
                                }
                            }
                            self._write_message(json.dumps(error_response))
                else:
                    # Method not found
                    if 'id' in data:
                        error_response = {
                            'jsonrpc': '2.0',
                            'id': data['id'],
                            'error': {
                                'code': JSONRPCError.METHOD_NOT_FOUND,
                                'message': f'Method {method_name} not found'
                            }
                        }
                        self._write_message(json.dumps(error_response))
                        
        except json.JSONDecodeError as e:
            # Parse error
            error_response = {
                'jsonrpc': '2.0',
                'id': None,
                'error': {
                    'code': JSONRPCError.PARSE_ERROR,
                    'message': 'Parse error'
                }
            }
            self._write_message(json.dumps(error_response))

    def call(self, method, params=None):
        """ Call a remote method, for now we ignore the response... """
        """TODO: Implement this function"""
        # Generate a message ID
        msg_id = getattr(self, '_msg_counter', 0) + 1
        self._msg_counter = msg_id
        
        # Create JSON-RPC request
        request = {
            'jsonrpc': '2.0',
            'id': msg_id,
            'method': method
        }
        
        if params is not None:
            request['params'] = params
            
        # Send the request
        self._write_message(json.dumps(request))

    def _handle_rpc_call(self):
        """TODO: Implement this function"""
        # Read a complete message
        message = self._read_message()
        if message:
            self.handle_json(message)

    def _content_length(self, line):
        """TODO: Implement this function"""
        # Parse Content-Length header
        line = line.strip()
        if line.startswith(b'Content-Length:'):
            try:
                length_str = line[len(b'Content-Length:'):].strip()
                return int(length_str)
            except ValueError:
                return None
        return None

    def _read_message(self):
        """TODO: Implement this function"""
        # Read headers until we find Content-Length
        content_length = None
        
        while True:
            line = self.rfile.readline()
            if not line:
                raise EOFError("Connection closed")
                
            # Check for Content-Length header
            length = self._content_length(line)
            if length is not None:
                content_length = length
                
            # Empty line indicates end of headers
            if line.strip() == b'':
                break
                
        if content_length is None:
            return None
            
        # Read the message body
        message_bytes = self.rfile.read(content_length)
        if len(message_bytes) != content_length:
            raise EOFError("Incomplete message")
            
        return message_bytes.decode('utf-8')

    def _write_message(self, msg):
        """TODO: Implement this function"""
        # Encode message as UTF-8
        message_bytes = msg.encode('utf-8')
        
        # Write Content-Length header
        header = f'Content-Length: {len(message_bytes)}\r\n\r\n'
        self.wfile.write(header.encode('utf-8'))
        
        # Write message body
        self.wfile.write(message_bytes)
        self.wfile.flush()


_RE_FIRST_CAP = re.compile('(.)([A-Z][a-z]+)')
_RE_ALL_CAP = re.compile('([a-z0-9])([A-Z])')


def _method_to_string(method):
    return _camel_to_underscore(
        method.replace("/", "__").replace("$", "")
    )


def _camel_to_underscore(string):
    s1 = _RE_FIRST_CAP.sub(r'\1_\2', string)
    return _RE_ALL_CAP.sub(r'\1_\2', s1).lower()
