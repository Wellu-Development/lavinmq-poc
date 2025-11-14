# LavinMQ Producer/Consumer POC

This project provides a Proof of Concept (POC) for using LavinMQ (a RabbitMQ alternative) for two common messaging patterns:
1.  **Classic Queues:** A reliable, work-distribution pattern using Producers and Consumers.
2.  **Streams:** A pattern for high-throughput, append-only logs, ideal for real-time data feeds.

Examples are provided in both Python and Node.js, and all configuration is managed via a `.env` file.

## 1. The "Why": Benefits of a Message-Driven Architecture

Adopting a message queue architecture offers significant advantages over traditional, direct API calls, especially when integrating critical systems. It provides:

*   **Guaranteed Processing and Data Integrity:** Once a message (like a sales order or inventory update) is accepted by the queue, it's safely stored until the receiving system can successfully process it. This "guaranteed delivery" eliminates the risk of losing critical data if the destination system is temporarily offline for maintenance or an unexpected restart. An order is only removed from the queue after the consumer confirms it has been processed successfully.

*   **Enhanced System Resilience and Decoupling:** The queue acts as a crucial buffer. During high-volume periods, it absorbs traffic spikes, preventing the destination system from becoming overloaded. This ensures stable, predictable performance and avoids system-wide slowdowns or crashes. The sending system doesn't need to know if the receiving system is online, busy, or undergoing an update. This allows development teams to deploy and maintain their respective systems independently, drastically reducing the risk of one system breaking another.

*   **Intelligent Error Handling:** If a specific message is malformed or fails to process, the message broker can automatically isolate it in a **"dead-letter queue"** for inspection. This prevents a single bad record from halting the entire data flow, ensuring that valid orders and updates continue to be processed without interruption.

*   **Future-Proof Scalability:** As transaction volume grows, you can increase processing power by simply adding more "consumer" instances to read from the queue in parallel. This can be done without any changes to the producing system, providing a clear and simple path to scale the architecture.

*   **Complete Traceability for Compliance and Audits:** The journey of every message can be tracked. We can log when an event was sent, when it entered the queue, and when it was processed. This creates an immutable audit trail, which is invaluable for regulatory compliance and simplifies debugging complex issues.

## 2. Setup & Prerequisites

### Create Configuration File
This project uses a `.env` file to manage configuration for usernames, passwords, and queue names. Create a file named `.env` in the root of the project with the following content:

```dotenv
# Environment variables for LavinMQ POC

# Credentials for the broker
LAVINMQ_USER=user
LAVINMQ_PASS=password
LAVINMQ_HOST=localhost

# Queue and Stream names
LAVINMQ_QUEUE=task_queue
LAVINMQ_STREAM=log_stream
LAVINMQ_DEAD_LETTER_EXCHANGE=dead_letter_exchange
LAVINMQ_DEAD_LETTER_QUEUE=dead_letter_queue
```

### Start the LavinMQ Container
You need Docker and `docker-compose` installed. To start the LavinMQ broker, run the following command from the root of the project. It will automatically load the variables from the `.env` file.

```bash
docker compose up -d
```

This will start a LavinMQ container in the background.
*   The broker will be available on `localhost:5672`.
*   The management UI is available at [http://localhost:15672](http://localhost:15672).
*   **Login Credentials:** The `LAVINMQ_USER` and `LAVINMQ_PASS` from your `.env` file.

### Troubleshooting Authentication

If you are having trouble logging in, please check the following:

1.  **`.env` File:** Make sure you have a `.env` file in the root of the project, and that it contains the `LAVINMQ_USER` and `LAVINMQ_PASS` variables.
2.  **Restart Container:** If you have recently created or modified the `.env` file, you **must** restart the container for the changes to take effect. You can do this by running:
    ```bash
    docker compose down && docker compose up -d
    ```
3.  **Default Credentials:** The default credentials for this project are `user` and `password`. If you have changed them in your `.env` file, use your custom credentials.

## 3. Use Case: Classic Work Queues

This pattern demonstrates how to distribute tasks to one or more workers. A producer sends tasks to a queue, and a consumer receives and processes them, sending an acknowledgment only when the work is complete.

### Python Example

1.  **Navigate to the directory:**
    ```bash
    cd python-example
    ```

2.  **Create a virtual environment and install dependencies with `uv`:**
    (If you don't have `uv`, install it with `pip install uv`).
    ```bash
    # Create the virtual environment
    uv venv

    # Activate the environment
    source .venv/bin/activate

    # Install dependencies
    uv pip sync requirements.txt
    ```

3.  **Run the consumer:**
    Open a terminal and run the consumer. It will wait for messages.
    ```bash
    python consumer.py
    ```

4.  **Run the producer:**
    Open a *second* terminal (with the virtual environment activated) and run the producer to send a message.
    ```bash
    python producer.py "A task with... three... dots..."
    ```

### Node.js Example

1.  **Navigate to the directory:**
    ```bash
    cd nodejs-example
    ```

2.  **Install dependencies:**
    ```bash
    npm install
    ```

3.  **Run the consumer:**
    Open a terminal and run the consumer.
    ```bash
    node consumer.js
    ```

4.  **Run the producer:**
    Open a *second* terminal and run the producer.
    ```bash
    node producer.js "Hello from Node.js"
    ```

## 4. The Power of Decoupling: Cross-Language Communication

This is the core benefit of a message broker. The producer and consumer don't need to be written in the same language.

**Scenario 1: Node.js Producer -> Python Consumer**

1.  Make sure your Python consumer from the `python-example` directory is running.
2.  In another terminal, navigate to the `nodejs-example` directory.
3.  Send a message using the Node.js producer:
    ```bash
    node producer.js "This message is from Node.js!"
    ```
4.  Observe the Python consumer terminal. You will see it receive the message.

**Scenario 2: Python Producer -> Node.js Consumer**

1.  Make sure your Node.js consumer from the `nodejs-example` directory is running.
2.  In another terminal, navigate to the `python-example` directory (and activate its virtual environment).
3.  Send a message using the Python producer:
    ```bash
    python producer.py "This message is from Python!"
    ```
4.  Observe the Node.js consumer terminal. It will receive and process the message seamlessly.

## 5. Use Case: Streams

Streams are an append-only log structure, perfect for high-throughput scenarios like logging or real-time event tracking.

### Python Stream Example

1.  **Navigate and set up the environment:**
    ```bash
    cd streams-example/python
    uv venv
    source .venv/bin/activate
    uv pip sync requirements.txt
    ```

2.  **Run the stream consumer:**
    ```bash
    python stream_consumer.py
    ```

3.  **Run the stream producer:**
    In a second, activated terminal:
    ```bash
    python stream_producer.py
    ```
    You will see log messages appear in the consumer's terminal in real-time.

### Node.js Stream Example

1.  **Navigate and install dependencies:**
    ```bash
    cd streams-example/nodejs
    npm install
    ```

2.  **Run the stream consumer:**
    ```bash
    node stream_consumer.js
    ```

3.  **Run the stream producer:**
    In a second terminal:
    ```bash
    node producer.js
    ```
    The consumer's terminal will immediately begin showing the log messages.

## 6. Practical Exercises to Understand the Benefits

Here are a few practical exercises you can perform to see the benefits of message queues in action.

### Exercise 1: Simulate a System Outage (Resilience)

This exercise demonstrates that no messages are lost even if the consumer is offline.

1.  Make sure no consumers are running. Stop any running `consumer.py` or `consumer.js` processes.
2.  Open a terminal and navigate to `nodejs-example`.
3.  Send several messages using the producer:
    ```bash
    node producer.js "Order #1"
    node producer.js "Order #2"
    node producer.js "Order #3"
    ```
4.  Go to the LavinMQ management UI at [http://localhost:15672](http://localhost:15672) and log in. You will see that the `task_queue` has 3 "Ready" messages waiting.
5.  Now, start the Python consumer in another terminal:
    ```bash
    cd ../python-example
    source .venv/bin/activate
    python consumer.py
    ```
6.  **Observe:** The consumer will immediately start processing the three messages that were waiting in the queue. This proves that the queue held the data safely while the consumer was down.

### Exercise 2: Scaling Out Consumers (Scalability)

This exercise shows how work is distributed among multiple workers.

1.  Open two separate terminals. In both, navigate to `python-example` and activate the virtual environment.
2.  Run the consumer in both terminals:
    ```bash
    python consumer.py
    ```
    You now have two "workers" listening to the same queue.
3.  Open a third terminal and navigate to `nodejs-example`.
4.  Send several messages with varying processing times:
    ```bash
    node producer.js "A quick task."
    node producer.js "A medium task.."
    node producer.js "A long task..."
    node producer.js "Another quick one."
    ```
5.  **Observe:** You will see the messages being distributed between the two Python consumers. LavinMQ sends the next available message to the next available consumer, effectively load-balancing the work.

### Exercise 3: Handling "Poison Pills" with a Dead-Letter Queue (Error Handling)

This exercise demonstrates how a "bad" message that causes an error can be automatically isolated without stopping other work.

1.  Make sure a consumer is running (`consumer.py` or `consumer.js`).
2.  Open a new terminal and navigate to the `nodejs-example` directory.
3.  Send a mix of "good" and "bad" messages. The consumers are now programmed to reject any message containing the word "error".
    ```bash
    node producer.js "This is a valid message"
    node producer.js "This message contains an error"
    node producer.js "This is another valid message"
    ```
4.  **Observe the consumer's terminal:** You will see the consumer process the first valid message, reject the "error" message, and then immediately process the final valid message. The flow of work is not blocked by the bad message.
5.  **Check the Dead-Letter Queue:** Go to the LavinMQ management UI at [http://localhost:15672](http://localhost:15672).
    *   Navigate to the "Queues" tab.
    *   You will see a new queue named `dead_letter_queue` (or whatever you configured in your `.env` file).
    *   Click on it. You will see it contains the message: "This message contains an error".
    *   This demonstrates that the problematic message has been safely isolated for later inspection and debugging, without affecting the main workflow.
