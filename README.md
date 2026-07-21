# RustChain Prometheus Exporter

Prometheus-compatible exporter for RustChain node metrics. Scrapes the RustChain node API and exposes metrics in Prometheus text exposition format.

## Features

- **Node Health** — uptime, version, sync status
- **Epoch Progress** — current epoch, slots remaining, time until next epoch
- **Miner Activity** — active miners count, hashrate, block production rate
- **Chain Statistics** — total supply, circulating supply, transaction count, fee pool

## Quick Start

```bash
# Install dependencies
pip install prometheus_client

# Run exporter
python rustchain_exporter.py --node-url https://node.rustchain.org --port 9100

# Scrape metrics
curl http://localhost:9100/metrics
```

## Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--node-url` | Required | RustChain node API URL |
| `--port` | 9100 | Port to listen on |
| `--scrape-interval` | 30 | Seconds between scrapes |
| `--timeout` | 10 | HTTP request timeout |

## Metrics

### Node Health
- `rustchain_node_health_up` — 1 if node is healthy, 0 otherwise
- `rustchain_node_version` — node version info (gauge)
- `rustchain_node_sync_status` — sync status code

### Epoch Progress
- `rustchain_epoch_current` — current epoch number
- `rustchain_epoch_slots_remaining` — slots remaining in current epoch
- `rustchain_epoch_time_to_next` — seconds until next epoch

### Miner Activity
- `rustchain_miners_active_count` — number of active miners
- `rustchain_miners_hashrate` — total network hashrate
- `rustchain_blocks_produced_rate` — blocks per second

### Chain Statistics
- `rustchain_total_supply` — total token supply
- `rustchain_circulating_supply` — circulating supply
- `rustchain_transaction_count` — total transactions
- `rustchain_fee_pool_balance` — fee pool balance

## Systemd Service

```ini
[Unit]
Description=RustChain Prometheus Exporter
After=network.target

[Service]
Type=simple
User=prometheus
WorkingDirectory=/opt/rustchain-exporter
ExecStart=/usr/bin/python3 /opt/rustchain-exporter/rustchain_exporter.py \
    --node-url https://node.rustchain.org \
    --port 9100 \
    --scrape-interval 30
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

## Prometheus Configuration

Add to your `prometheus.yml`:

```yaml
scrape_configs:
  - job_name: 'rustchain'
    static_configs:
      - targets: ['localhost:9100']
    scrape_interval: 30s
```

## Grafana Dashboard

Import `grafana-dashboard.json` for a pre-built dashboard showing:
- Node health overview
- Epoch progress timeline
- Miner activity heatmap
- Chain statistics trends

## Verification

```bash
# Test exporter
python rustchain_exporter.py --node-url https://node.rustchain.org --port 9100 &
sleep 2
curl http://localhost:9100/metrics

# Expected output:
# HELP rustchain_node_health_up Whether node is healthy
# TYPE rustchain_node_health_up gauge
# rustchain_node_health_up 1
# ...
```

## Troubleshooting

- **Connection refused**: Ensure node URL is correct and accessible
- **Timeout errors**: Increase `--timeout` or check network
- **Empty metrics**: Verify node API endpoints are available

## License

MIT

## Bounty

Scottcjn/rustchain-bounties#504
