# RustChain Prometheus Exporter

Prometheus-compatible exporter for RustChain node metrics.

## Quick Start

```bash
python rustchain_exporter.py --node-url https://node.rustchain.org --port 9100
```

## Metrics Exposed

- `rustchain_health_status` — Node health (1=healthy, 0=unhealthy)
- `rustchain_epoch_current` — Current epoch number
- `rustchain_miners_active_count` — Number of active miners
- `rustchain_hall_of_fame_count` — Hall of Fame entries
- `rustchain_fee_pool_balance` — Fee pool balance
- `rustchain_stats_block_count` — Total blocks produced

## Systemd Service

```bash
sudo cp systemd/rustchain-exporter.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now rustchain-exporter
```

## Verification

```bash
curl http://localhost:9100/metrics
```

## Bounty

Scottcjn/rustchain-bounties#504
