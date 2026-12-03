
import os
import json
import base64
import hashlib
import time
from pathlib import Path

from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives.ciphers.aead import AESGCM


BASE_DIR = Path(__file__).resolve().parent
KEY_DIR = BASE_DIR / "keys"
MAX_FILE_SIZE = 10 * 1024 * 1024

KEY_DIR.mkdir(exist_ok=True)


class CryptoEngine:

    def __init__(self):
        self.public_key_path = KEY_DIR / "public.pem"
        self.private_key_path = KEY_DIR / "private.pem"

    # GENERATE RSA KEY
    def generate_keys(self, password=None):

        if self.private_key_path.exists() or self.public_key_path.exists():
            raise FileExistsError(
                "Kunci sudah tersedia. Jangan menimpa kunci lama."
            )

        private_key = rsa.generate_private_key(
            public_exponent=65537,
            key_size=3072
        )

        public_key = private_key.public_key()

        encryption = (
            serialization.BestAvailableEncryption(password.encode())
            if password
            else serialization.NoEncryption()
        )

        private_bytes = private_key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=encryption
        )

        public_bytes = public_key.public_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PublicFormat.SubjectPublicKeyInfo
        )

        fd = os.open(
            self.private_key_path,
            os.O_WRONLY | os.O_CREAT | os.O_EXCL,
            0o600
        )

        with os.fdopen(fd, "wb") as file:
            file.write(private_bytes)

        with self.public_key_path.open("xb") as file:
            file.write(public_bytes)

        return {
            "public_key": str(self.public_key_path),
            "private_key": str(self.private_key_path),
            "key_size": 3072
        }

    # LOAD PUBLIC KEY
    def load_public_key(self):
        return serialization.load_pem_public_key(
            self.public_key_path.read_bytes()
        )

    # LOAD PRIVATE KEY
    def load_private_key(self, password=None):
        return serialization.load_pem_private_key(
            self.private_key_path.read_bytes(),
            password=password.encode() if password else None
        )

    # SHA-256 HASH
    @staticmethod
    def calculate_hash(data):
        return hashlib.sha256(data).hexdigest()

    # BASE64 ENCODING
    @staticmethod
    def encode(data):
        return base64.b64encode(data).decode("ascii")

    # BASE64 DECODING
    @staticmethod
    def decode(data):
        return base64.b64decode(data, validate=True)

    # RSA OAEP PADDING
    @staticmethod
    def rsa_padding():
        return padding.OAEP(
            mgf=padding.MGF1(
                algorithm=hashes.SHA256()
            ),
            algorithm=hashes.SHA256(),
            label=None
        )

    # ENCRYPT DATA
    def encrypt_data(self, data, filename="data.txt"):

        if len(data) > MAX_FILE_SIZE:
            raise ValueError(
                "Ukuran data melebihi batas maksimal 10 MiB."
            )

        start_time = time.perf_counter()

        public_key = self.load_public_key()

        aes_key = AESGCM.generate_key(bit_length=256)
        nonce = os.urandom(12)

        metadata = {
            "filename": Path(filename).name,
            "size": len(data),
            "sha256": self.calculate_hash(data)
        }

        aad = json.dumps(
            metadata,
            sort_keys=True
        ).encode("utf-8")

        ciphertext = AESGCM(aes_key).encrypt(
            nonce,
            data,
            aad
        )

        encrypted_key = public_key.encrypt(
            aes_key,
            self.rsa_padding()
        )

        package = {
            "version": 1,
            "algorithm": "RSA-3072 + AES-256-GCM",
            "metadata": metadata,
            "encrypted_key": self.encode(encrypted_key),
            "nonce": self.encode(nonce),
            "ciphertext": self.encode(ciphertext)
        }

        elapsed = time.perf_counter() - start_time

        return package, elapsed

    # DECRYPT DATA
    def decrypt_data(self, package, password=None):

        start_time = time.perf_counter()

        if package.get("version") != 1:
            raise ValueError("Format file tidak didukung.")

        private_key = self.load_private_key(password)

        encrypted_key = self.decode(
            package["encrypted_key"]
        )

        nonce = self.decode(package["nonce"])

        ciphertext = self.decode(
            package["ciphertext"]
        )

        metadata = package["metadata"]

        aad = json.dumps(
            metadata,
            sort_keys=True
        ).encode("utf-8")

        aes_key = private_key.decrypt(
            encrypted_key,
            self.rsa_padding()
        )

        plaintext = AESGCM(aes_key).decrypt(
            nonce,
            ciphertext,
            aad
        )

        if len(plaintext) > MAX_FILE_SIZE:
            raise ValueError("Ukuran data tidak valid.")

        if len(plaintext) != metadata["size"]:
            raise ValueError("Ukuran data tidak sesuai.")

        if self.calculate_hash(plaintext) != metadata["sha256"]:
            raise ValueError("Integritas data tidak valid.")

        elapsed = time.perf_counter() - start_time

        return plaintext, metadata, elapsed

    # ENCRYPT FILE
    def encrypt_file(self, input_path, output_path):

        input_path = Path(input_path)
        output_path = Path(output_path)

        if input_path.stat().st_size > MAX_FILE_SIZE:
            raise ValueError(
                "Ukuran file melebihi batas maksimal 10 MiB."
            )

        with input_path.open("rb") as file:
            data = file.read(MAX_FILE_SIZE + 1)

        package, elapsed = self.encrypt_data(
            data,
            input_path.name
        )

        with output_path.open("x", encoding="utf-8") as file:
            json.dump(package, file)

        return {
            "filename": input_path.name,
            "original_size": len(data),
            "encrypted_size": output_path.stat().st_size,
            "sha256": self.calculate_hash(data),
            "time": elapsed,
            "output": str(output_path)
        }

    # DECRYPT FILE
    def decrypt_file(
        self,
        input_path,
        output_path,
        password=None
    ):

        input_path = Path(input_path)
        output_path = Path(output_path)

        if input_path.stat().st_size > 15 * 1024 * 1024:
            raise ValueError("File terenkripsi terlalu besar.")

        with input_path.open("r", encoding="utf-8") as file:
            package = json.load(file)

        data, metadata, elapsed = self.decrypt_data(
            package,
            password
        )

        with output_path.open("xb") as file:
            file.write(data)

        return {
            "filename": metadata["filename"],
            "size": len(data),
            "sha256": self.calculate_hash(data),
            "integrity": "VALID",
            "time": elapsed,
            "output": str(output_path)
        }

    # ENCRYPT TEXT
    def encrypt_text(self, text):

        package, elapsed = self.encrypt_data(
            text.encode("utf-8"),
            "text.txt"
        )

        result = self.encode(
            json.dumps(package).encode("utf-8")
        )

        return result, elapsed

    # DECRYPT TEXT
    def decrypt_text(self, encrypted_text, password=None):

        package = json.loads(
            self.decode(encrypted_text)
        )

        data, metadata, elapsed = self.decrypt_data(
            package,
            password
        )

        return data.decode("utf-8"), elapsed
