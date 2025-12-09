import asyncio
from main import PromoMonitor

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Samsung Cashback Promo Monitor")
    parser.add_argument('--ui', action='store_true', help='Start only the UI server')
    args = parser.parse_args()
    if args.ui:
        from ui_server import run_ui_server
        run_ui_server()
    else:
        monitor = PromoMonitor()
        asyncio.run(monitor.run())
