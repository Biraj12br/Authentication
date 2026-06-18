from confluent_kafka import Producer
import json
from config import KAFKA_BOOTSTRAP, OTP_TOPIC
from MFA_Service.utils.logger import logger


producer = Producer({'bootstrap.servers': KAFKA_BOOTSTRAP,
                     })

def send_otp_email(email, otp):
    message = json.dumps({
        "email": email,
        "otp": otp
    })
    producer.produce(OTP_TOPIC, message.encode('utf-8'))
    producer.flush()


def send_email_async(email, otp):
    try:
        payload = {
            "email": email,
            "otp": otp
        }

        producer.produce(
            topic=OTP_TOPIC,
            value=json.dumps(payload).encode('utf-8'),

        )

        # Trigger delivery
        producer.flush()

    except Exception as e:
        logger.error(f"Kafka failed: {str(e)}")
        raise e