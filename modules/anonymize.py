from cryptography.fernet import Fernet

# Generate a key once (save if you want to decrypt later)
key = Fernet.generate_key()
fernet = Fernet(key)

def anonymize_patient(name, contact):
    anon_name = f"ANON_{str(abs(hash(name)))[:4]}"
    anon_contact = f"XXX-XXX-{contact[-4:]}"
    return anon_name, anon_contact

def encrypt_data(data):
    return fernet.encrypt(data.encode()).decode()

def decrypt_data(enc_data):
    return fernet.decrypt(enc_data.encode()).decode()
