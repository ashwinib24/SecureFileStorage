import os, json, hashlib, time
from Crypto.Cipher import AES

META_FILE = "metadata.json"

def encrypt_file(filepath, password):
    with open(filepath, "rb") as f:
        data = f.read()

    key = hashlib.sha256(password.encode()).digest()
    iv = os.urandom(16)
    cipher = AES.new(key, AES.MODE_CFB, iv)
    encrypted_data = iv + cipher.encrypt(data)  # prepend IV

    enc_filepath = filepath + ".enc"
    with open(enc_filepath, "wb") as f:
        f.write(encrypted_data)
        f.flush()
        os.fsync(f.fileno())

    file_hash = hashlib.sha256(data).hexdigest()
    metadata = {
        "original_file": os.path.basename(filepath),
        "encrypted_file": os.path.basename(enc_filepath),
        "sha256": file_hash,
        "size_bytes": len(data),
        "encrypted_on": time.strftime("%Y-%m-%d %H:%M:%S")
    }

    # Save metadata
    all_meta = {}
    if os.path.exists(META_FILE):
        with open(META_FILE, "r") as f:
            try:
                all_meta = json.load(f)
            except:
                all_meta = {}
    all_meta[enc_filepath] = metadata
    with open(META_FILE, "w") as f:
        json.dump(all_meta, f, indent=4)

    return enc_filepath, metadata


def decrypt_file(enc_filepath, password):
    with open(enc_filepath, "rb") as f:
        encrypted_data = f.read()

    key = hashlib.sha256(password.encode()).digest()
    iv = encrypted_data[:16]
    cipher = AES.new(key, AES.MODE_CFB, iv)
    decrypted_data = cipher.decrypt(encrypted_data[16:])

    # Load metadata
    if not os.path.exists(META_FILE):
        raise ValueError("Metadata file missing!")
    with open(META_FILE, "r") as f:
        meta_all = json.load(f)

    metadata = meta_all.get(enc_filepath)
    if metadata is None:
        raise ValueError("Metadata for this file not found!")

    # Verify hash
    if hashlib.sha256(decrypted_data).hexdigest() != metadata["sha256"]:
        raise ValueError("Hash mismatch! File may be corrupted or wrong password.")

    dec_filepath = enc_filepath.replace(".enc", "")
    with open(dec_filepath, "wb") as f:
        f.write(decrypted_data)
        f.flush()
        os.fsync(f.fileno())

    return dec_filepath, metadata
