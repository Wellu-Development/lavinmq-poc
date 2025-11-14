#!/usr/bin/env node

require('dotenv').config(); // Load environment variables from .env file

const amqp = require('amqplib');

// Get connection details from environment variables
const lavinmqUser = process.env.LAVINMQ_USER || 'user';
const lavinmqPass = process.env.LAVINMQ_PASS || 'password';
const lavinmqQueue = process.env.LAVINMQ_QUEUE || 'task_queue';
const lavinmqHost = process.env.LAVINMQ_HOST || "localhost";
const deadLetterExchange = process.env.LAVINMQ_DEAD_LETTER_EXCHANGE || "dead_letter_exchange";
const amqpUrl = `amqp://${lavinmqUser}:${lavinmqPass}@${lavinmqHost}:5672/${lavinmqUser}`;

async function main() {
  let connection;
  try {
    // Connect to LavinMQ
    connection = await amqp.connect(amqpUrl);
    const channel = await connection.createChannel();

    const msg = process.argv.slice(2).join(' ') || "Hello World!";

    // Assert the queue with dead-lettering enabled to ensure it matches the consumer's declaration
    await channel.assertQueue(lavinmqQueue, {
      durable: true,
      arguments: {
        'x-dead-letter-exchange': deadLetterExchange
      }
    });

    // Publish the message
    channel.sendToQueue(lavinmqQueue, Buffer.from(msg), {
      persistent: true
    });

    console.log(" [x] Sent '%s'", msg);
    await channel.close();
  } catch (err) {
    console.warn(err);
  } finally {
    if (connection) await connection.close();
  }
}

main();
