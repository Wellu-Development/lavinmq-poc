# LavinMQ Producer/Consumer POC (Prueba de Concepto)

Este proyecto proporciona una Prueba de Concepto (POC) para usar LavinMQ (una alternativa a RabbitMQ) para dos patrones de mensajería comunes:

1.  **Colas Clásicas:** Un patrón confiable de distribución de trabajo usando Productores y Consumidores.
2.  **Streams (Flujos):** Un patrón para registros de solo-añadir (append-only) de alto rendimiento, ideal para flujos de datos en tiempo real.

Se proporcionan ejemplos en Python y Node.js, y toda la configuración se gestiona a través de un archivo `.env`.

## 1. El "Porqué": Beneficios de una Arquitectura Dirigida por Mensajes

Adoptar una arquitectura de colas de mensajes ofrece ventajas significativas sobre las llamadas a API directas y tradicionales, especialmente al integrar sistemas críticos. Proporciona:

- **Procesamiento Garantizado e Integridad de Datos:** Una vez que un mensaje (como una orden de venta o una actualización de inventario) es aceptado por la cola, se almacena de forma segura hasta que el sistema receptor pueda procesarlo con éxito. Esta "entrega garantizada" elimina el riesgo de perder datos críticos si el sistema de destino está temporalmente fuera de línea por mantenimiento o un reinicio inesperado. Una orden solo se elimina de la cola después de que el consumidor confirma que ha sido procesada con éxito.

- **Resiliencia del Sistema y Desacoplamiento Mejorados:** La cola actúa como un búfer crucial. Durante los períodos de alto volumen, absorbe los picos de tráfico, evitando que el sistema de destino se sobrecargue. Esto asegura un rendimiento estable y predecible y evita ralentizaciones o caídas en todo el sistema. El sistema emisor no necesita saber si el sistema receptor está en línea, ocupado o en medio de una actualización. Esto permite a los equipos de desarrollo desplegar y mantener sus respectivos sistemas de forma independiente, reduciendo drásticamente el riesgo de que un sistema rompa al otro.

- **Manejo Inteligente de Errores:** Si un mensaje específico está mal formado o falla al procesarse, el message broker puede aislarlo automáticamente en una **"cola de mensajes muertos" (dead-letter queue)** para su inspección. Esto evita que un solo registro erróneo detenga todo el flujo de datos, asegurando que las órdenes y actualizaciones válidas continúen procesándose sin interrupción.

- **Escalabilidad a Prueba de Futuro:** A medida que el volumen de transacciones crece, puedes aumentar la capacidad de procesamiento simplemente añadiendo más instancias "consumidoras" para leer de la cola en paralelo. Esto se puede hacer sin ningún cambio en el sistema productor, proporcionando un camino claro y sencillo para escalar la arquitectura.

- **Trazabilidad Completa para Cumplimiento y Auditorías:** Se puede rastrear el viaje de cada mensaje. Podemos registrar cuándo se envió un evento, cuándo entró en la cola y cuándo fue procesado. Esto crea una pista de auditoría inmutable, que es invaluable para el cumplimiento normativo y simplifica la depuración de problemas complejos.

## 2. Configuración y Prerrequisitos

### Crear Archivo de Configuración

Este proyecto utiliza un archivo `.env` para gestionar la configuración de nombres de usuario, contraseñas y nombres de cola. Crea un archivo llamado `.env` en la raíz del proyecto con el siguiente contenido:

```dotenv
# Variables de entorno para la POC de LavinMQ

# Credenciales para el broker
LAVINMQ_USER=user
LAVINMQ_PASS=password
LAVINMQ_HOST=localhost

# Nombres de Cola y Stream
LAVINMQ_QUEUE=task_queue
LAVINMQ_STREAM=log_stream
```

### Iniciar el Contenedor de LavinMQ

Necesitas tener Docker y `docker-compose` instalados. Para iniciar el broker de LavinMQ, ejecuta el siguiente comando desde la raíz del proyecto. Cargará automáticamente las variables desde el archivo `.env`.

```bash
docker compose up -d
```

Esto iniciará un contenedor de LavinMQ en segundo plano.

- El broker estará disponible en `localhost:5672`.
- La interfaz de usuario de gestión está disponible en [http://localhost:15672](http://localhost:15672).
- **Credenciales de Acceso:** El `LAVINMQ_USER` y `LAVINMQ_PASS` de tu archivo `.env`.

## 3. Caso de Uso: Colas de Trabajo Clásicas

Este patrón demuestra cómo distribuir tareas a uno o más trabajadores. Un productor envía tareas a una cola, y un consumidor las recibe y procesa, enviando una confirmación solo cuando el trabajo está completo.

### Ejemplo en Python

1.  **Navega al directorio:**

    ```bash
    cd python-example
    ```

2.  **Crea un entorno virtual e instala las dependencias con `uv`:**
    (Si no tienes `uv`, instálalo con `pip install uv`).

    ```bash
    # Crea el entorno virtual
    uv venv

    # Activa el entorno
    source .venv/bin/activate

    # Instala las dependencias
    uv pip sync requirements.txt
    ```

3.  **Ejecuta el consumidor:**
    Abre una terminal y ejecuta el consumidor. Esperará mensajes.

    ```bash
    python consumer.py
    ```

4.  **Ejecuta el productor:**
    Abre una _segunda_ terminal (con el entorno virtual activado) y ejecuta el productor para enviar un mensaje.
    ```bash
    python producer.py "Una tarea con... tres... puntos..."
    ```

### Ejemplo en Node.js

1.  **Navega al directorio:**

    ```bash
    cd nodejs-example
    ```

2.  **Instala las dependencias:**

    ```bash
    npm install
    ```

3.  **Ejecuta el consumidor:**
    Abre una terminal y ejecuta el consumidor.

    ```bash
    node consumer.js
    ```

4.  **Ejecuta el productor:**
    Abre una _segunda_ terminal y ejecuta el productor.
    ```bash
    node producer.js "Hola desde Node.js"
    ```

## 4. El Poder del Desacoplamiento: Comunicación Multi-Lenguaje

Este es el beneficio principal de un message broker. El productor y el consumidor no necesitan estar escritos en el mismo lenguaje.

**Escenario 1: Productor de Node.js -> Consumidor de Python**

1.  Asegúrate de que tu consumidor de Python del directorio `python-example` esté en ejecución.
2.  En otra terminal, navega al directorio `nodejs-example`.
3.  Envía un mensaje usando el productor de Node.js:
    ```bash
    node producer.js "¡Este mensaje es de Node.js!"
    ```
4.  Observa la terminal del consumidor de Python. Verás que recibe el mensaje.

**Escenario 2: Productor de Python -> Consumidor de Node.js**

1.  Asegúrate de que tu consumidor de Node.js del directorio `nodejs-example` esté en ejecución.
2.  En otra terminal, navega al directorio `python-example` (y activa su entorno virtual).
3.  Envía un mensaje usando el productor de Python:
    ```bash
    python producer.py "¡Este mensaje es de Python!"
    ```
4.  Observa la terminal del consumidor de Node.js. Recibirá y procesará el mensaje sin problemas.

## 5. Caso de Uso: Streams (Flujos)

Los streams son una estructura de registro de solo-añadir, perfecta para escenarios de alto rendimiento como el registro de logs o el seguimiento de eventos en tiempo real.

### Ejemplo de Stream en Python

1.  **Navega y configura el entorno:**

    ```bash
    cd streams-example/python
    uv venv
    source .venv/bin/activate
    uv pip sync requirements.txt
    ```

2.  **Ejecuta el consumidor de stream:**

    ```bash
    python stream_consumer.py
    ```

3.  **Ejecuta el productor de stream:**
    En una segunda terminal activada:
    ```bash
    python stream_producer.py
    ```
    Verás aparecer mensajes de log en la terminal del consumidor en tiempo real.

### Ejemplo de Stream en Node.js

1.  **Navega e instala las dependencias:**

    ```bash
    cd streams-example/nodejs
    npm install
    ```

2.  **Ejecuta el consumidor de stream:**

    ```bash
    node stream_consumer.js
    ```

3.  **Ejecuta el productor de stream:**
    En una segunda terminal:
    ```bash
    node stream_producer.js
    ```
    La terminal del consumidor comenzará a mostrar inmediatamente los mensajes de log.

## 6. Ejercicios Prácticos para Entender los Beneficios

Aquí tienes algunos ejercicios prácticos que puedes realizar para ver los beneficios de las colas de mensajes en acción.

### Ejercicio 1: Simular una Caída del Sistema (Resiliencia)

Este ejercicio demuestra que no se pierden mensajes aunque el consumidor esté fuera de línea.

1.  Asegúrate de que no haya consumidores en ejecución. Detén cualquier proceso `consumer.py` o `consumer.js` que esté corriendo.
2.  Abre una terminal y navega a `nodejs-example`.
3.  Envía varios mensajes usando el productor:
    ```bash
    node producer.js "Orden #1"
    node producer.js "Orden #2"
    node producer.js "Orden #3"
    ```
4.  Ve a la interfaz de gestión de LavinMQ en [http://localhost:15672](http://localhost:15672) e inicia sesión. Verás que la `task_queue` tiene 3 mensajes "Listos" esperando.
5.  Ahora, inicia el consumidor de Python en otra terminal:
    ```bash
    cd ../python-example
    source .venv/bin/activate
    python consumer.py
    ```
6.  **Observa:** El consumidor comenzará inmediatamente a procesar los tres mensajes que estaban esperando en la cola. Esto demuestra que la cola guardó los datos de forma segura mientras el consumidor estaba caído.

### Ejercicio 2: Escalar Consumidores (Escalabilidad)

Este ejercicio muestra cómo se distribuye el trabajo entre múltiples trabajadores.

1.  Abre dos terminales separadas. En ambas, navega a `python-example` y activa el entorno virtual.
2.  Ejecuta el consumidor en ambas terminales:
    ```bash
    python consumer.py
    ```
    Ahora tienes dos "trabajadores" escuchando la misma cola.
3.  Abre una tercera terminal y navega a `nodejs-example`.
4.  Envía varios mensajes con tiempos de procesamiento variables:
    ```bash
    node producer.js "Una tarea rápida."
    node producer.js "Una tarea mediana.."
    node producer.js "Una tarea larga..."
    node producer.js "Otra rápida."
    ```
5.  **Observa:** Verás que los mensajes se distribuyen entre los dos consumidores de Python. LavinMQ envía el siguiente mensaje disponible al siguiente consumidor disponible, balanceando la carga de trabajo de manera efectiva.

### Ejercicio 3: Manejo de "Mensajes Venenosos" (Manejo de Errores)

Este ejercicio simula cómo un sistema puede aislar un mensaje "malo" que causa un error, sin detener otros trabajos. (Nota: Esto requiere una configuración más avanzada de colas de mensajes muertos no incluida en esta POC básica).

1.  **Tarea Conceptual:** Modifica el código del consumidor (`consumer.py`) para que lance una excepción si el cuerpo del mensaje contiene la palabra "error".
2.  Modifica el productor para enviar una mezcla de mensajes buenos y malos:
    ```bash
    node producer.js "Este es un mensaje válido"
    node producer.js "Este mensaje contiene un error"
    node producer.js "Este es otro mensaje válido"
    ```
3.  **Observa:** Sin una cola de mensajes muertos, el consumidor se quedaría atascado en un bucle, fallando repetidamente en el mensaje malo y sin procesar nunca el siguiente mensaje válido.
4.  **La Solución (Avanzado):** Con un "dead-letter exchange" configurado, después de algunos intentos fallidos, el broker movería automáticamente el mensaje "venenoso" a una cola separada para su inspección posterior, permitiendo que el consumidor continúe con los mensajes válidos.
