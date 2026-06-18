As part of the EBPP platform modernization, I designed and developed two versions of a standalone Multi-Factor Authentication (MFA) microservice. The service was responsible for securely authenticating users before allowing access to sensitive payment operations.
The service evolved from a basic OTP-based authentication system (V1) to a highly scalable, configurable, and enterprise-ready authentication platform (V2).

MFA Service V1

Objective
The initial version of the MFA service was developed to separate authentication from the monolithic application and provide OTP-based user verification through a dedicated microservice.

Key Features-
REST APIs for MFA initiation and verification.
OTP generation using secure random algorithms.
OTP validation with configurable expiration time.
Support for Email and SMS OTP delivery.
User authentication integrated with the EBPP platform.
Stateless microservice design for horizontal scalability.

MFA Service V2

Objective
Version 2 was built to make the MFA service highly configurable, extensible, scalable, and suitable for enterprise deployments while supporting multiple authentication strategies.
Designed and implemented the MFA microservice from scratch.
Developed secure OTP generation and verification APIs.
Integrated Email and SMS notification providers.
Added retry limits and expiration handling.
Developed configurable authentication policies for different clients.
Built scalable REST APIs following microservice architecture.
Containerized the service using Docker.
Implemented centralized logging and monitoring.
Collaborated with other microservices within the EBPP ecosystem.
