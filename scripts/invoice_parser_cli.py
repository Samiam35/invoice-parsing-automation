import argparse
from pathlib import Path
import invoice_extractor_base as base  

def main():
    parser = argparse.ArgumentParser(
        description="Invoice PDF Parser CLI (uses config/config.json by default)"
    )
    parser.add_argument(
        "--file",
        type=str,
        help="Process a single PDF (filename only, inside data_dir from config). If omitted, processes all PDFs."
    )
    parser.add_argument(
        "--config",
        type=str,
        help="Path to a config.json to override the default (e.g., config/alt_config.json)"
    )

    args = parser.parse_args()

    if args.config:
        base.CONFIG_PATH = Path(args.config).resolve()

    # Run (prints ✅ / ❌ messages; errors go to logs)
    base.process_pdfs(args.file)

if __name__ == "__main__":
    main()