#!/usr/bin/env python3
"""
RustChain Prometheus Exporter

Scrapes RustChain node API and exposes metrics in Prometheus format.

Usage:
    python rustchain_exporter.py --node-url https://node.rustchain.org --port 9100
"""

import argparse
import json
import sys
import time
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError


class RustChainExporter:
    """Prometheus exporter for RustChain node metrics."""
    
    def __init__(self, node_url: str, scrape_interval: int = 30):
        self.node_url = node_url.rstrip('/')
        self.scrape_interval = scrape_interval
        self.last_scrape_time = 0
        self.metrics_cache = {}
        self.errors = []
    
    def scrape_node(self) -> dict:
        """Scrape metrics from RustChain node API."""
        endpoints = {
            'health': f'{self.node_url}/api/health',
            'epoch': f'{self.node_url}/api/epoch',
            'miner_activity': f'{self.node_url}/api/miners/active',
            'hall_of_fame': f'{self.node_url}/api/hall-of-fame',
            'fee_pool': f'{self.node_url}/api/fees/pool',
            'stats': f'{self.node_url}/api/stats',
        }
        
        metrics = {}
        
        for name, url in endpoints.items():
            try:
                req = Request(url, headers={'User-Agent': 'RustChainPromExporter/1.0'})
                with urlopen(req, timeout=10) as resp:
                    data = json.loads(resp.read())
                    metrics[f'rustchain_{name}_status'] = 1
                    metrics[f'rustchain_{name}_timestamp'] = time.time()
            except (URLError, HTTPError, json.JSONDecodeError) as e:
                metrics[f'rustchain_{name}_status'] = 0
                self.errors.append(f'{name}: {str(e)}')
        
        return metrics
    
    def format_prometheus(self, metrics: dict) -> str:
        """Format metrics in Prometheus text exposition format."""
        lines = []
        
        for metric_name, value in sorted(metrics.items()):
            if isinstance(value, float):
                lines.append(f'{metric_name} {value:.6f}')
            elif isinstance(value, int):
                lines.append(f'{metric_name} {value}')
            else:
                lines.append(f'{metric_name} 0')
        
        return '\n'.join(lines) + '\n'
    
    def get_metrics(self) -> str:
        """Get current metrics, scraping if needed."""
        now = time.time()
        
        if now - self.last_scrape_time >= self.scrape_interval or not self.metrics_cache:
            self.metrics_cache = self.scrape_node()
            self.last_scrape_time = now
        
        return self.format_prometheus(self.metrics_cache)


class MetricsHandler(BaseHTTPRequestHandler):
    """HTTP handler for /metrics endpoint."""
    
    exporter = None
    
    def do_GET(self):
        if self.path == '/metrics':
            metrics = self.exporter.get_metrics()
            self.send_response(200)
            self.send_header('Content-Type', 'text/plain; version=0.0.4; charset=utf-8')
            self.end_headers()
            self.wfile.write(metrics.encode())
        elif self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'status': 'ok'}).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        """Suppress default logging."""
        pass


def main():
    parser = argparse.ArgumentParser(
        description='RustChain Prometheus Exporter',
    )
    parser.add_argument(
        '--node-url',
        required=True,
        help='RustChain node URL (e.g., https://node.rustchain.org)',
    )
    parser.add_argument(
        '--port',
        type=int,
        default=9100,
        help='Port to listen on (default: 9100)',
    )
    parser.add_argument(
        '--scrape-interval',
        type=int,
        default=30,
        help='Scrape interval in seconds (default: 30)',
    )
    
    args = parser.parse_args()
    
    exporter = RustChainExporter(
        node_url=args.node_url,
        scrape_interval=args.scrape_interval,
    )
    
    MetricsHandler.exporter = exporter
    
    server = HTTPServer(('0.0.0.0', args.port), MetricsHandler)
    
    print(f"🚀 RustChain Prometheus Exporter")
    print(f"   Node URL: {args.node_url}")
    print(f"   Listening on: http://0.0.0.0:{args.port}")
    print(f"   Scrape interval: {args.scrape_interval}s")
    print(f"\n📊 Metrics endpoint: http://localhost:{args.port}/metrics")
    print(f"💚 Health endpoint: http://localhost:{args.port}/health")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n\n🛑 Stopping exporter...")
        server.shutdown()


if __name__ == '__main__':
    main()
