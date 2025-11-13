import pika
import sys
import os

# Get connection details from environment variables with defaults
lavinmq_user = os.getenv('LAVINMQ_USER', 'user')
lavinmq_pass = os.getenv('LAVINMQ_PASS', 'password')
lavinmq_queue = os.getenv('LAVINMQ_QUEUE', 'task_queue')

# Connect to LavinMQ
credentials = pika.PlainCredentials(lavinmq_user, lavinmq_pass)
connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost', credentials=credentials))
channel = connection.channel()

# Declare a durable queue
channel.queue_declare(queue=lavinmq_queue, durable=True)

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
