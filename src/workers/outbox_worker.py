from __future__ import annotations

import asyncio
import signal

from omnixys_outbox import OutboxProcessor
from structlog import get_logger

from src.container import container

logger = get_logger(__name__)


async def run() -> None:
    stop_event = asyncio.Event()

    def request_stop() -> None:
        stop_event.set()

    loop = asyncio.get_running_loop()
    for signum in (signal.SIGINT, signal.SIGTERM):
        loop.add_signal_handler(signum, request_stop)

    logger.info("outbox_worker_started")
    try:
        while not stop_event.is_set():
            async with container() as request_container:
                processor = await request_container.get(OutboxProcessor)
                processed = await processor.process_batch(limit=100, max_retries=5)
                logger.info("outbox_batch_processed", processed=processed)
            try:
                await asyncio.wait_for(stop_event.wait(), timeout=5.0)
            except TimeoutError:
                continue
    finally:
        logger.info("outbox_worker_stopped")
        await container.close()


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()
