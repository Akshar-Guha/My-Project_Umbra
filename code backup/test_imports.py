import sys

sys.path.insert(0, "/app")

try:
    import aio_pika
    from aio_pika import ExchangeType

    print("Successfully imported aio_pika and ExchangeType")
    print(f"ExchangeType: {ExchangeType}")
    print(f"ExchangeType.TOPIC: {ExchangeType.TOPIC}")
except Exception as e:
    print(f"Error importing: {e}")
    import traceback

    traceback.print_exc()
