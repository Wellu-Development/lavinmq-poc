import pika
import time
import os
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

# Get connection details from environment variables
lavinmq_user = os.getenv('LAVINMQ_USER', 'user')
lavinmq_pass = os.getenv('LAVINMQ_PASS', 'password')
lavinmq_queue = os.getenv('LAVINMQ_QUEUE', 'task_queue')
lavinmq_host = os.getenv('LAVINMQ_HOST') or 'localhost'
dead_letter_exchange = os.getenv('LAVINMQ_DEAD_LETTER_EXCHANGE', 'dead_letter_exchange')
dead_letter_queue = os.getenv('LAVINMQ_DEAD_LETTER_QUEUE', 'dead_letter_queue')

# Connect to LavinMQ
credentials = pika.PlainCredentials(lavinmq_user, lavinmq_pass)
connection = pika.BlockingConnection(
    pika.ConnectionParameters(host=lavinmq_host, credentials=credentials, virtual_host=lavinmq_user))
channel = connection.channel()

# Declare the dead-letter exchange and queue
channel.exchange_declare(exchange=dead_letter_exchange, exchange_type='fanout', durable=True)
channel.queue_declare(queue=dead_letter_queue, durable=True)
channel.queue_bind(exchange=dead_letter_exchange, queue=dead_letter_queue)

# Declare the main queue with dead-lettering enabled
channel.queue_declare(
    queue=lavinmq_queue,
    durable=True,
    arguments={
        'x-dead-letter-exchange': dead_letter_exchange
    }
)

print(' [*] Waiting for messages. To exit press CTRL+C')

def callback(ch, method, properties, body):
    """Function to process messages from the queue."""
    message = body.decode()
    print(f" [x] Received '{message}'")

    if "error" in message:
        print(" [!] Found 'error' in message. Rejecting and sending to dead-letter queue.")
        # Reject the message without requeueing, sending it to the DLX
        ch.basic_reject(delivery_tag=method.delivery_tag, requeue=False)
    else:
        # Simulate work
        time.sleep(body.count(b'.'))
        print(" [x] Done")
        # Acknowledge the message
        ch.basic_ack(delivery_tag=method.delivery_tag)

# Set up the consumer
channel.basic_qos(prefetch_count=1) # Process one message at a time
channel.basic_consume(queue=lavinmq_queue, on_message_callback=callback)

# Start consuming
channel.start_consuming()
