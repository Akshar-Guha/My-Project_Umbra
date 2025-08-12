is #!/usr/bin/env python3
"""
Python-based SSL Certificate Generator
Generates self-signed certificates using Python's cryptography library (no OpenSSL required).
"""

import os
import sys
from pathlib import Path
from datetime import datetime, timedelta
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.hazmat.primitives import serialization


class PythonSSLGenerator:
    """Generate SSL certificates using Python cryptography library."""
    
    def __init__(self, base_dir: str = None):
        self.base_dir = Path(base_dir) if base_dir else Path(__file__).parent.parent
        self.ssl_dir = self.base_dir / "ssl"
        self.services = [
            "user-service",
            "course-service", 
            "recommendation-service",
            "business-service"
        ]
        
    def install_cryptography(self):
        """Install cryptography library if not available."""
        try:
            import cryptography
            print("✅ Cryptography library is available")
            return True
        except ImportError:
            print("📦 Installing cryptography library...")
            try:
                import subprocess
                subprocess.check_call([sys.executable, "-m", "pip", "install", "cryptography"])
                print("✅ Cryptography library installed successfully")
                return True
            except Exception as e:
                print(f"❌ Failed to install cryptography library: {e}")
                return False
    
    def create_ssl_directory(self):
        """Create SSL directory structure."""
        self.ssl_dir.mkdir(exist_ok=True)
        (self.ssl_dir / "dev").mkdir(exist_ok=True)
        (self.ssl_dir / "prod").mkdir(exist_ok=True)
        print(f"✅ Created SSL directory structure at {self.ssl_dir}")
        
    def generate_private_key(self):
        """Generate a private key."""
        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )
        return private_key
    
    def generate_self_signed_cert(self, service_name: str, days: int = 365):
        """Generate self-signed certificate for a service using Python."""
        cert_dir = self.ssl_dir / "dev" / service_name
        cert_dir.mkdir(exist_ok=True)
        
        key_file = cert_dir / "private.key"
        cert_file = cert_dir / "certificate.crt"
        
        try:
            # Generate private key
            private_key = self.generate_private_key()
            
            # Generate certificate
            subject = issuer = x509.Name([
                x509.NameAttribute(NameOID.COUNTRY_NAME, "US"),
                x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "California"),
                x509.NameAttribute(NameOID.LOCALITY_NAME, "San Francisco"),
                x509.NameAttribute(NameOID.ORGANIZATION_NAME, "Umbra Educational Platform"),
                x509.NameAttribute(NameOID.COMMON_NAME, f"{service_name}.local"),
            ])
            
            cert = x509.CertificateBuilder().subject_name(
                subject
            ).issuer_name(
                issuer
            ).public_key(
                private_key.public_key()
            ).serial_number(
                x509.random_serial_number()
            ).not_valid_before(
                datetime.utcnow()
            ).not_valid_after(
                datetime.utcnow() + timedelta(days=days)
            ).add_extension(
                x509.SubjectAlternativeName([
                    x509.DNSName(f"{service_name}.local"),
                    x509.DNSName("localhost"),
                    x509.IPAddress("127.0.0.1"),
                ]),
                critical=False,
            ).sign(private_key, hashes.SHA256())
            
            # Write private key
            with open(key_file, "wb") as f:
                f.write(private_key.private_bytes(
                    encoding=serialization.Encoding.PEM,
                    format=serialization.PrivateFormat.PKCS8,
                    encryption_algorithm=serialization.NoEncryption()
                ))
            
            # Write certificate
            with open(cert_file, "wb") as f:
                f.write(cert.public_bytes(serialization.Encoding.PEM))
            
            print(f"✅ Generated self-signed certificate for {service_name}")
            return str(key_file), str(cert_file)
            
        except Exception as e:
            print(f"❌ Failed to generate certificate for {service_name}: {e}")
            return None, None
    
    def generate_all_certificates(self):
        """Generate certificates for all services."""
        print("🔒 Generating SSL certificates for all microservices using Python...")
        
        certificates = {}
        for service in self.services:
            key_file, cert_file = self.generate_self_signed_cert(service)
            if key_file and cert_file:
                certificates[service] = {
                    "key": key_file,
                    "cert": cert_file
                }
        
        return certificates
    
    def create_hosts_file_entries(self):
        """Create hosts file entries for local SSL testing."""
        hosts_entries = []
        for service in self.services:
            hosts_entries.append(f"127.0.0.1 {service}.local")
        
        hosts_file = self.ssl_dir / "hosts_entries.txt"
        with open(hosts_file, 'w') as f:
            f.write("# Add these entries to your hosts file for local SSL testing\n")
            f.write("# Windows: C:\\Windows\\System32\\drivers\\etc\\hosts\n")
            f.write("# Linux/Mac: /etc/hosts\n\n")
            for entry in hosts_entries:
                f.write(f"{entry}\n")
        
        print(f"✅ Created hosts file entries at {hosts_file}")
        return hosts_entries
    
    def create_simple_https_config(self):
        """Create a simple HTTPS configuration for development."""
        config_content = f"""
# HTTPS Configuration for Umbra Educational Platform

## Development Setup (Self-Signed Certificates)

### 1. Certificates Generated
SSL certificates have been generated for all microservices:
"""
        
        for service in self.services:
            config_content += f"- {service}: ssl/dev/{service}/\n"
        
        config_content += """
### 2. Hosts File Configuration
Add these entries to your hosts file:
"""
        
        for service in self.services:
            config_content += f"127.0.0.1 {service}.local\n"
        
        config_content += """
### 3. Service URLs (HTTPS)
After starting services with SSL support:
"""
        
        ports = [8000, 8001, 8002, 8003]
        for i, service in enumerate(self.services):
            config_content += f"- {service}: https://{service}.local:{ports[i]}/\n"
        
        config_content += """
### 4. Starting Services with HTTPS
```bash
# Start individual service with SSL
python microservices/user-service/main.py

# Or use environment variable to enable SSL
set SSL_ENABLED=true
python microservices/user-service/main.py
```

### 5. Testing HTTPS
```bash
# Test with curl (ignore self-signed certificate warnings)
curl -k https://user-service.local:8000/health

# Test with Python requests
import requests
requests.get('https://user-service.local:8000/health', verify=False)
```

### 6. Browser Testing
- Navigate to https://user-service.local:8000/
- Accept the self-signed certificate warning
- Service should load with HTTPS

## Production Setup (Let's Encrypt)
For production deployment, use Let's Encrypt or cloud provider SSL termination.
"""
        
        config_file = self.ssl_dir / "HTTPS_SETUP.md"
        with open(config_file, 'w') as f:
            f.write(config_content)
        
        print(f"✅ Created HTTPS setup guide at {config_file}")
        return config_file
    
    def setup_https_infrastructure(self):
        """Set up complete HTTPS infrastructure using Python."""
        print("🔒 Setting up HTTPS infrastructure using Python cryptography...")
        
        # Install cryptography library if needed
        if not self.install_cryptography():
            return False
        
        try:
            # Create directory structure
            self.create_ssl_directory()
            
            # Generate certificates
            certificates = self.generate_all_certificates()
            
            if not certificates:
                print("❌ No certificates were generated")
                return False
            
            # Create configuration files
            self.create_hosts_file_entries()
            self.create_simple_https_config()
            
            print("\n🎉 HTTPS infrastructure setup complete!")
            print("\n📋 Next steps:")
            print("1. Add hosts file entries (see ssl/hosts_entries.txt)")
            print("2. Start services - they will automatically use HTTPS if certificates are found")
            print("3. Test with: curl -k https://user-service.local:8000/health")
            print("4. View setup guide: ssl/HTTPS_SETUP.md")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to setup HTTPS infrastructure: {e}")
            return False


def main():
    """Main function for HTTPS setup."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Generate HTTPS certificates using Python")
    parser.add_argument("--service", help="Generate certificate for specific service only")
    parser.add_argument("--days", type=int, default=365, help="Certificate validity in days")
    
    args = parser.parse_args()
    
    generator = PythonSSLGenerator()
    
    if args.service:
        generator.create_ssl_directory()
        generator.generate_self_signed_cert(args.service, args.days)
    else:
        generator.setup_https_infrastructure()


if __name__ == "__main__":
    main()
