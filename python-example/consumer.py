import pika
import time
import os
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

# Get connection details from environment variables with defaults
lavinmq_user = os.getenv('LAVINMQ_USER', 'user')
lavinmq_pass = os.getenv('LAVINMQ_PASS', 'password')
lavinmq_queue = os.getenv('LAVINMQ_QUEUE', 'task_queue')
lavinmq_host = os.getenv('LAVINMQ_HOST') or 'localhost' 
# Connect to LavinMQ
credentials = pika.PlainCredentials(lavinmq_user, lavinmq_pass)
connection = pika.BlockingConnection(
    pika.ConnectionParameters(host=lavinmq_host, credentials=credentials, virtual_host=lavinmq_user))
channel = connection.channel()

# Declare the queue to ensure it exists
channel.queue_declare(queue=lavinmq_queue, durable=True)
print(' [*] Waiting for messages. To exit press CTRL+C')

def callback(ch, method, properties, body):
    """Function to process messages from the queue."""
    print(f" [x] Received {body.decode()}")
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
