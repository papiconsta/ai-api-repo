import base64, hashlib, hmac, json

# Test secret for this exercise only (never reuse it in the real app)
SECRET_SERVER_KEY = "af9e4169de587af6f7cd9fa2bbd0ba7b2fbd126a5635f906c351db0e1aebb858"

HEADER = {"alg": "HS256", "typ": "JWT"}  # algorithm and type


def b64url(data: bytes) -> str:
    """Base64url-encode bytes and strip the '=' padding (that's how JWT does it)."""
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def to_json_bytes(obj: dict) -> bytes:
    """Compact JSON, no spaces: the same bytes PyJWT produces."""
    return json.dumps(obj, separators=(",", ":")).encode()


def encode_JWT(payload: dict, secret: str) -> str:
    # 1. ENCODE (not encrypt!) header and payload: anyone can decode these
    encoded_header = b64url(to_json_bytes(HEADER))
    encoded_payload = b64url(to_json_bytes(payload))

    # 2. SIGN "header.payload" with the secret -> 32 raw bytes
    signing_input = f"{encoded_header}.{encoded_payload}"
    signature = hmac.new(secret.encode(), signing_input.encode(), hashlib.sha256).digest()

    # 3. Encode the signature too, and join all three parts
    encoded_signature = b64url(signature)
    return f"{signing_input}.{encoded_signature}"


if __name__ == "__main__":
    import jwt

    payload = {"user_id": "1", "sub": "1", "exp": 1765720000}  # user ID, subject, expiration time

    mine = encode_JWT(payload, SECRET_SERVER_KEY)
    real = jwt.encode(payload, SECRET_SERVER_KEY, algorithm="HS256")

    print("mine :", mine)
    print("pyjwt:", real)
    print("match:", mine == real)
