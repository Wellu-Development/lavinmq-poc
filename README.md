# LavinMQ Producer/Consumer POC

This project provides a Proof of Concept (POC) for using LavinMQ (a RabbitMQ alternative) for two common messaging patterns:
1.  **Classic Queues:** A reliable, work-distribution pattern using Producers and Consumers.
2.  **Streams:** A pattern for high-throughput, append-only logs, ideal for real-time data feeds.

Examples are provided in both Python and Node.js, and all configuration is managed via a `.env` file.

## 1. Setup & Prerequisites

### Create Configuration File
This project uses a `.env` file to manage configuration for usernames, passwords, and queue names. Create a file named `.env` in the root of the project with the following content:

```dotenv
# Environment variables for LavinMQ POC

# Credentials for the broker
LAVINMQ_USER=user
LAVINMQ_PASS=password

# Queue and Stream names
LAVINMQ_QUEUE=task_queue
LAVINMQ_STREAM=log_stream
```

### Start the LavinMQ Container
You need Docker and `docker-compose` installed. To start the LavinMQ broker, run the following command from the root of the project. It will automatically load the variables from the `.env` file.

```bash
docker-compose up -d
```

This will start a LavinMQ container in the background.
*   The broker will be available on `localhost:5672`.
*   The management UI is available at [http://localhost:15672](http://localhost:15672).
*   **Login Credentials:** The `LAVINMQ_USER` and `LAVINMQ_PASS` from your `.env` file.

## 2. Use Case: Classic Work Queues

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
    uv pip install -r requirements.txt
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

## 3. The Power of Decoupling: Cross-Language Communication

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

## 4. Use Case: Streams

Streams are an append-only log structure, perfect for high-throughput scenarios like logging or real-time event tracking.

### Python Stream Example

1.  **Navigate and set up the environment:**
    ```bash
    cd streams-example/python
    uv venv
    source .venv/bin/activate
    uv pip install -r requirements.txt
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
    node stream_producer.js
    ```
    The consumer's terminal will immediately begin showing the log messages.