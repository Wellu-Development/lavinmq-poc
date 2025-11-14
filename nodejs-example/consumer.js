#!/usr/bin/env node

require("dotenv").config(); // Load environment variables from .env file

const amqp = require("amqplib");

// Get connection details from environment variables with defaults
const lavinmqUser = process.env.LAVINMQ_USER || "user";
const lavinmqPass = process.env.LAVINMQ_PASS || "password";
const lavinmqQueue = process.env.LAVINMQ_QUEUE || "task_queue";
const lavinmqHost = process.env.LAVINMQ_HOST || "localhost";
const amqpUrl = `amqp://${lavinmqUser}:${lavinmqPass}@${lavinmqHost}:5672/${lavinmqUser}`;

async function main() {
  try {
    const connection = await amqp.connect(amqpUrl);
    const channel = await connection.createChannel();

    await channel.assertQueue(lavinmqQueue, {
      durable: true,
    });

    // Process one message at a time
    channel.prefetch(1);

    console.log(
      " [*] Waiting for messages in %s. To exit press CTRL+C",
      lavinmqQueue
    );

    channel.consume(
      lavinmqQueue,
      (msg) => {
        if (msg !== null) {
          const content = msg.content.toString();
          console.log(" [x] Received %s", content);

          // Simulate work
          const secs = content.split(".").length - 1;
          setTimeout(() => {
            console.log(" [x] Done");
            // Acknowledge the message
            channel.ack(msg);
          }, secs * 1000);
        }
      },
      {
        noAck: false, // Ensure acknowledgements are sent
      }
    );
  } catch (err) {
    console.warn(err);
  }
}

main();
