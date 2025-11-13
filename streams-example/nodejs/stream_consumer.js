#!/usr/bin/env node

const amqp = require('amqplib');

// Get connection details from environment variables with defaults
const lavinmqUser = process.env.LAVINMQ_USER || 'user';
const lavinmqPass = process.env.LAVINMQ_PASS || 'password';
const streamName = process.env.LAVINMQ_STREAM || 'log_stream';
const amqpUrl = `amqp://${lavinmqUser}:${lavinmqPass}@localhost`;

async function main() {
  try {
    const connection = await amqp.connect(amqpUrl);
    const channel = await connection.createChannel();
    
    await channel.assertQueue(streamName, {
      durable: true,
      arguments: {
        'x-queue-type': 'stream'
      }
    });

    console.log(" [*] Waiting for logs from stream '%s'. To exit press CTRL+C", streamName);

    channel.consume(streamName, (msg) => {
      if (msg !== null) {
        console.log(" [x] Received %s", msg.content.toString());
      }
    }, {
      noAck: true,
      arguments: {
        'x-stream-offset': 'first' // Start from the beginning
      }
    });
  } catch (err) {
    console.warn(err);
  }
}

main();
