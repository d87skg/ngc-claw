#!/usr/bin/env python3
"""
Simple HTTPS proxy to capture Cline's request to MiMo API
Usage: 
1. Run this script: python proxy.py
2. Add to hosts file: 127.0.0.1 token-plan-cn.xiaomimimo.com
3. Use Cline normally - requests will be logged here
"""

import http.server
import ssl
import json
import urllib.request
import urllib.error
from http.server import HTTPServer, BaseHTTPRequestHandler

class ProxyHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        # Read request body
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length)
        
        # Try to parse as JSON
        try:
            data = json.loads(body)
            print("\n" + "="*60)
            print("CAPTURED REQUEST FROM CLINE")
            print("="*60)
            print(f"Path: {self.path}")
            print(f"Headers:")
            for key, value in self.headers.items():
                if key.lower() == 'authorization':
                    print(f"  {key}: {value[:20]}...")
                else:
                    print(f"  {key}: {value}")
            print(f"\nBody (formatted):")
            print(json.dumps(data, indent=2, ensure_ascii=False))
            print(f"\nModel field: {data.get('model', 'NOT FOUND')}")
            print("="*60)
        except:
            print(f"\nRaw body: {body[:500]}")
        
        # Forward to real API
        real_url = f"https://token-plan-cn.xiaomimimo.com{self.path}"
        
        try:
            req = urllib.request.Request(real_url, data=body, method='POST')
            for key, value in self.headers.items():
                if key.lower() not in ['host', 'content-length']:
                    req.add_header(key, value)
            
            with urllib.request.urlopen(req) as response:
                response_body = response.read()
                self.send_response(response.status)
                for key, value in response.headers.items():
                    if key.lower() not in ['transfer-encoding']:
                        self.send_header(key, value)
                self.end_headers()
                self.wfile.write(response_body)
                print(f"\nResponse status: {response.status}")
        except urllib.error.HTTPError as e:
            error_body = e.read()
            print(f"\nError response: {e.code}")
            print(f"Body: {error_body.decode('utf-8', errors='replace')[:500]}")
            self.send_response(e.code)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(error_body)
        except Exception as e:
            print(f"\nProxy error: {e}")
            self.send_response(502)
            self.end_headers()
    
    def log_message(self, format, *args):
        # Suppress default logging
        pass

def main():
    server_address = ('127.0.0.1', 443)
    
    # Try to create HTTPS server
    try:
        httpd = HTTPServer(server_address, ProxyHandler)
        
        # Generate self-signed cert if needed
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain('cert.pem', 'key.pem')
        httpd.socket = context.wrap_socket(httpd.socket, server_side=True)
        
        print(f"HTTPS Proxy running on https://127.0.0.1:443")
        print("Waiting for Cline requests...")
        print("\nIMPORTANT: Add to hosts file first:")
        print("  127.0.0.1 token-plan-cn.xiaomimimo.com")
        print("\nPress Ctrl+C to stop")
        httpd.serve_forever()
    except FileNotFoundError:
        print("Need to generate SSL certificate first.")
        print("Run: openssl req -x509 -newkey rsa:2048 -keyout key.pem -out cert.pem -days 1 -nodes -subj '/CN=localhost'")
    except PermissionError:
        print("Permission denied for port 443. Try running as Administrator.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == '__main__':
    main()