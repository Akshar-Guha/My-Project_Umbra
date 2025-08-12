#!/usr/bin/env python3
"""
SSL Certificate Generator for Microservices
Generates self-signed certificates for development and prepares for Let's Encrypt in production.
"""

import os
import subprocess
import sys
from pathlib import Path
from datetime import datetime, timedelta


class SSLCertificateGenerator:
    """Generate SSL certificates for microservices."""

    def __init__(self, base_dir: str = None):
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent.parent
        self.ssl_dir = self.base_dir / "ssl"
        self.services = [
            "user-service",
            "course-service",
            "recommendation-service",
            "business-service",
        ]

    def create_ssl_directory(self):
        """Create SSL directory structure."""
        self.ssl_dir.mkdir(exist_ok=True)
        (self.ssl_dir / "dev").mkdir(exist_ok=True)
        (self.ssl_dir / "prod").mkdir(exist_ok=True)
        print(f"✅ Created SSL directory structure at {self.ssl_dir}")

    def generate_self_signed_cert(self, service_name: str, days: int = 365):
        """Generate self-signed certificate for a service."""
        cert_dir = self.ssl_dir / "dev" / service_name
        cert_dir.mkdir(exist_ok=True)

        key_file = cert_dir / "private.key"
        cert_file = cert_dir / "certificate.crt"

        # Generate private key
        subprocess.run(
            ["openssl", "genrsa", "-out", str(key_file), "2048"],
            check=True,
            capture_output=True,
        )

        # Generate certificate
        subprocess.run(
            [
                "openssl",
                "req",
                "-new",
                "-x509",
                "-key",
                str(key_file),
                "-out",
                str(cert_file),
                "-days",
                str(days),
                "-subj",
                f"/C=US/ST=CA/L=SF/O=UmbraEdu/CN={service_name}.local",
            ],
            check=True,
            capture_output=True,
        )

        print(f"✅ Generated self-signed certificate for {service_name}")
        return key_file, cert_file

    def generate_all_certificates(self):
        """Generate certificates for all services."""
        print("🔒 Generating SSL certificates for all microservices...")

        certificates = {}
        for service in self.services:
            try:
                key_file, cert_file = self.generate_self_signed_cert(service)
                certificates[service] = {"key": str(key_file), "cert": str(cert_file)}
            except subprocess.CalledProcessError as e:
                print(f"❌ Failed to generate certificate for {service}: {e}")

        return certificates

    def create_nginx_ssl_config(self):
        """Create Nginx SSL configuration for reverse proxy."""
        nginx_config = """
events {
    worker_connections 1024;
}

http {
    upstream user_service {
        server user-service:8000;
    }
    
    upstream course_service {
        server course-service:8001;
    }
    
    upstream recommendation_service {
        server recommendation-service:8002;
    }
    
    upstream business_service {
        server business-service:8003;
    }
    
    # Redirect HTTP to HTTPS
    server {
        listen 80;
        server_name _;
        return 301 https://$host$request_uri;
    }
    
    # User Service HTTPS
    server {
        listen 443 ssl;
        server_name user-service.local;
        
        ssl_certificate /etc/ssl/certs/user-service/certificate.crt;
        ssl_certificate_key /etc/ssl/certs/user-service/private.key;
        
        location / {
            proxy_pass http://user_service;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
    
    # Course Service HTTPS
    server {
        listen 443 ssl;
        server_name course-service.local;
        
        ssl_certificate /etc/ssl/certs/course-service/certificate.crt;
        ssl_certificate_key /etc/ssl/certs/course-service/private.key;
        
        location / {
            proxy_pass http://course_service;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
    
    # Recommendation Service HTTPS
    server {
        listen 443 ssl;
        server_name recommendation-service.local;
        
        ssl_certificate /etc/ssl/certs/recommendation-service/certificate.crt;
        ssl_certificate_key /etc/ssl/certs/recommendation-service/private.key;
        
        location / {
            proxy_pass http://recommendation_service;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
    
    # Business Service HTTPS
    server {
        listen 443 ssl;
        server_name business-service.local;
        
        ssl_certificate /etc/ssl/certs/business-service/certificate.crt;
        ssl_certificate_key /etc/ssl/certs/business-service/private.key;
        
        location / {
            proxy_pass http://business_service;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
"""

        nginx_file = self.ssl_dir / "nginx-ssl.conf"
        with open(nginx_file, "w") as f:
            f.write(nginx_config)

        print(f"✅ Created Nginx SSL configuration at {nginx_file}")
        return nginx_file

    def create_docker_compose_ssl(self):
        """Create Docker Compose configuration with SSL support."""
        docker_compose_ssl = """
version: '3.8'

services:
  # SSL Reverse Proxy
  nginx-ssl:
    image: nginx:alpine
    ports:
      - "443:443"
      - "80:80"
    volumes:
      - ./ssl/nginx-ssl.conf:/etc/nginx/nginx.conf
      - ./ssl/dev:/etc/ssl/certs
    depends_on:
      - user-service
      - course-service
      - recommendation-service
      - business-service
    networks:
      - umbra-network

  # Microservices (internal HTTP, SSL terminated at nginx)
  user-service:
    build: ./microservices/user-service
    environment:
      - DATABASE_URL=postgresql://user:password@user-db:5432/userdb
      - SSL_ENABLED=false  # Internal communication
    depends_on:
      - user-db
    networks:
      - umbra-network

  course-service:
    build: ./microservices/course-service
    environment:
      - DATABASE_URL=postgresql://user:password@course-db:5432/coursedb
      - SSL_ENABLED=false
    depends_on:
      - course-db
    networks:
      - umbra-network

  recommendation-service:
    build: ./microservices/recommendation-service
    environment:
      - DATABASE_URL=postgresql://user:password@recommendation-db:5432/recommendationdb
      - SSL_ENABLED=false
    depends_on:
      - recommendation-db
    networks:
      - umbra-network

  business-service:
    build: ./microservices/business-service
    environment:
      - DATABASE_URL=postgresql://user:password@business-db:5432/businessdb
      - SSL_ENABLED=false
    depends_on:
      - business-db
    networks:
      - umbra-network

  # Databases
  user-db:
    image: postgres:13-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: userdb
    networks:
      - umbra-network

  course-db:
    image: postgres:13-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: coursedb
    networks:
      - umbra-network

  recommendation-db:
    image: postgres:13-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: recommendationdb
    networks:
      - umbra-network

  business-db:
    image: postgres:13-alpine
    environment:
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
      POSTGRES_DB: businessdb
    networks:
      - umbra-network

  rabbitmq:
    image: rabbitmq:3-management-alpine
    environment:
      RABBITMQ_DEFAULT_USER: admin
      RABBITMQ_DEFAULT_PASS: password
    networks:
      - umbra-network

networks:
  umbra-network:
    driver: bridge
"""

        compose_file = self.base_dir / "docker-compose-ssl.yml"
        with open(compose_file, "w") as f:
            f.write(docker_compose_ssl)

        print(f"✅ Created SSL Docker Compose configuration at {compose_file}")
        return compose_file

    def check_openssl(self):
        """Check if OpenSSL is available."""
        try:
            subprocess.run(["openssl", "version"], check=True, capture_output=True)
            return True
        except (subprocess.CalledProcessError, FileNotFoundError):
            return False

    def setup_ssl_infrastructure(self):
        """Set up complete SSL infrastructure."""
        print("🔒 Setting up SSL infrastructure for Umbra Educational Platform...")

        # Check prerequisites
        if not self.check_openssl():
            print("❌ OpenSSL not found. Please install OpenSSL first.")
            print(
                "   Windows: Download from https://slproweb.com/products/Win32OpenSSL.html"
            )
            print("   Or use: choco install openssl")
            return False

        try:
            # Create directory structure
            self.create_ssl_directory()

            # Generate certificates
            certificates = self.generate_all_certificates()

            # Create configuration files
            self.create_nginx_ssl_config()
            self.create_docker_compose_ssl()

            print("\n🎉 SSL infrastructure setup complete!")
            print("\n📋 Next steps:")
            print(
                "1. Start services with SSL: docker-compose -f docker-compose-ssl.yml up"
            )
            print("2. Add to hosts file:")
            for service in self.services:
                print(f"   127.0.0.1 {service}.local")
            print("3. Access services via HTTPS:")
            for service in self.services:
                print(f"   https://{service}.local/")

            return True

        except Exception as e:
            print(f"❌ Failed to setup SSL infrastructure: {e}")
            return False


def main():
    """Main function for SSL certificate generation."""
    import argparse

    parser = argparse.ArgumentParser(
        description="Generate SSL certificates for microservices"
    )
    parser.add_argument(
        "--service", help="Generate certificate for specific service only"
    )
    parser.add_argument(
        "--days", type=int, default=365, help="Certificate validity in days"
    )
    parser.add_argument(
        "--setup", action="store_true", help="Setup complete SSL infrastructure"
    )

    args = parser.parse_args()

    generator = SSLCertificateGenerator()

    if args.setup:
        generator.setup_ssl_infrastructure()
    elif args.service:
        generator.create_ssl_directory()
        generator.generate_self_signed_cert(args.service, args.days)
    else:
        generator.setup_ssl_infrastructure()


if __name__ == "__main__":
    main()
