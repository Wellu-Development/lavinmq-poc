#!/usr/bin/env node

const amqp = require('amqplib');

// Get connection details from environment variables with defaults
const lavinmqUser = process.env.LAVINMQ_USER || 'user';
const lavinmqPass = process.env.LAVINMQ_PASS || 'password';
const streamName = process.env.LAVINMQ_STREAM || 'log_stream';
const amqpUrl = `amqp://${lavinmqUser}:${lavinmqPass}@localhost`;

async function main() {
  let connection;
  try {
    connection = await amqp.connect(amqpUrl);
    const channel = await connection.createChannel();

    // Assert a stream queue
    await channel.assertQueue(streamName, {
      durable: true,
      arguments: {
        'x-queue-type': 'stream'
      }
    });

    console.log(`[*] Producer started. Sending logs to stream '${streamName}'. Press CTRL+C to exit.`);

    let counter = 0;
    setInterval(() => {
      counter++;
      const msg = `Log entry #${counter}: This is a test log.`;
      channel.sendToQueue(streamName, Buffer.from(msg));
      console.log(" [x] Sent '%s'", msg);
    }, 1000);

  } catch (err) {
    console.warn(err);
    if (connection) await connection.close();
  }
}

main();
