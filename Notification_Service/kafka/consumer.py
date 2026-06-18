from confluent_kafka import Consumer
import json
from Notification_Service.utils.email_service import send_email
from Notification_Service.utils.logger import logger
from config import KAFKA_BOOTSTRAP, OTP_TOPIC

def start_consumer():
    consumer = Consumer({
        'bootstrap.servers': KAFKA_BOOTSTRAP,
        'group.id': 'notification-group',
        'auto.offset.reset': 'earliest'
    })

    consumer.subscribe([OTP_TOPIC])

    logger.info("Kafka Consumer Started...")

    while True:
        msg = consumer.poll(2.0)

        if msg is None:
            continue

        if msg.error():
            logger.error(f"Consumer error: {msg.error()}")
            continue

        try:
            data = json.loads(msg.value().decode('utf-8'))

            email = data.get("email")
            message = data.get("otp")

            send_email(email, message)

            logger.info(f"Email sent to {email}")

        except KeyboardInterrupt :
            print("Message Consumed")

        except Exception as e:
            logger.error(f"Processing failed: {str(e)}")