import requests
import socket

SERVICES = {
    "user-service": 8000,
    "course-service": 8001,
    "recommendation-service": 8002,
    "business-service": 8003,
}


def check_service(name, port):
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(2)  # 2 Second Connection Timeout
    result = sock.connect_ex(("127.0.0.1", port))
    if result == 0:
        print(f"- {name}: UP")
    else:
        print(f"- {name}: DOWN")


if __name__ == "__main__":
    print("Checking microservice status...")
    for name, port in SERVICES.items():
        check_service(name, port)
    print(
        "\nNote: The notification-service is a listener and is not checked by this script."
    )
