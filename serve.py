import http.server, functools, sys
H = http.server.SimpleHTTPRequestHandler
H.extensions_map.update({'.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8'})
http.server.ThreadingHTTPServer(('127.0.0.1', int(sys.argv[2]) if len(sys.argv)>2 else 8765), functools.partial(H, directory=sys.argv[1])).serve_forever()
