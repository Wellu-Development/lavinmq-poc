import pika
import sys
import os
from dotenv import load_dotenv

load_dotenv() # Load environment variables from .env file

# Get connection details from environment variables
lavinmq_user = os.getenv('LAVINMQ_USER', 'user')
lavinmq_pass = os.getenv('LAVINMQ_PASS', 'password')
lavinmq_queue = os.getenv('LAVINMQ_QUEUE', 'task_queue')
lavinmq_host = os.getenv('LAVINMQ_HOST') or 'localhost'
dead_letter_exchange = os.getenv('LAVINMQ_DEAD_LETTER_EXCHANGE', 'dead_letter_exchange')

# Connect to LavinMQ
credentials = pika.PlainCredentials(lavinmq_user, lavinmq_pass)
connection = pika.BlockingConnection(
    pika.ConnectionParameters(host=lavinmq_host, credentials=credentials, virtual_host=lavinmq_user))
channel = connection.channel()

# Declare the queue with dead-lettering enabled to ensure it matches the consumer's declaration
channel.queue_declare(
    queue=lavinmq_queue,
    durable=True,
    arguments={
        'x-dead-letter-exchange': dead_letter_exchange
    }
)

# Get message from command line arguments
message = ' '.join(sys.argv[1:]) or "Hello World!"

# Publish the message
channel.basic_publish(
    exchange='',
    routing_key=lavinmq_queue,
    body=message,
    properties=pika.BasicProperties(
        delivery_mode=2,  # make message persistent
    ))

print(f" [x] Sent '{message}'")
connection.close()
