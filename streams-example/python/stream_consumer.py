import pika
import os
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

# Get connection details from environment variables with defaults
lavinmq_user = os.getenv('LAVINMQ_USER', 'user')
lavinmq_pass = os.getenv('LAVINMQ_PASS', 'password')
stream_name = os.getenv('LAVINMQ_STREAM', 'log_stream')
lavinmq_host = os.getenv('LAVINMQ_HOST') or 'localhost'

# Connect to LavinMQ
credentials = pika.PlainCredentials(lavinmq_user, lavinmq_pass)
connection = pika.BlockingConnection(
    pika.ConnectionParameters(host=lavinmq_host, credentials=credentials, virtual_host=lavinmq_user))
channel = connection.channel()

# Declare the stream to ensure it exists
channel.queue_declare(
    queue=stream_name,
    durable=True,
    arguments={'x-queue-type': 'stream'}
)

print(f" [*] Waiting for logs from stream '{stream_name}'. To exit press CTRL+C")

def callback(ch, method, properties, body):
    """Callback function to process messages from the stream."""
    print(f" [x] Received {body.decode()}")
    ch.basic_ack(delivery_tag=method.delivery_tag)

# Set up the consumer to read from the beginning of the stream
channel.basic_consume(
    queue=stream_name,
    on_message_callback=callback,
    auto_ack=False, # Streams do not require manual acks in the same way
    arguments={'x-stream-offset': 'first'} # Start from the beginning
)

try:
    channel.start_consuming()
except KeyboardInterrupt:
    print("Consumer stopped.")
finally:
    connection.close()
