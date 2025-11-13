import pika
import time
import sys
import os

# Get connection details from environment variables with defaults
lavinmq_user = os.getenv('LAVINMQ_USER', 'user')
lavinmq_pass = os.getenv('LAVINMQ_PASS', 'password')
stream_name = os.getenv('LAVINMQ_STREAM', 'log_stream')

# Connect to LavinMQ
credentials = pika.PlainCredentials(lavinmq_user, lavinmq_pass)
connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost', credentials=credentials))
channel = connection.channel()

# Declare a stream
channel.queue_declare(
    queue=stream_name,
    durable=True,
    arguments={'x-queue-type': 'stream'}
)

print(f"[*] Producer started. Sending logs to stream '{stream_name}'. Press CTRL+C to exit.")

try:
    counter = 0
    while True:
        counter += 1
        message = f"Log entry #{counter}: This is a test log."
        channel.basic_publish(
            exchange='',
            routing_key=stream_name,
            body=message
        )
        print(f" [x] Sent '{message}'")
        time.sleep(1)
except KeyboardInterrupt:
    print("Producer stopped.")
finally:
    connection.close()
