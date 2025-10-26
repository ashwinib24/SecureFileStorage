import sys, os
from PyQt5 import QtWidgets
from aes_crypto import encrypt_file, decrypt_file

class SecureFileStorageApp(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("🔒 Secure File Storage System")
        self.setGeometry(200, 150, 500, 400)

        self.file_path = ""
        self.init_ui()

        # Auto-create folders for organization
        os.makedirs("Encrypted", exist_ok=True)
        os.makedirs("Decrypted", exist_ok=True)

    def init_ui(self):
        layout = QtWidgets.QVBoxLayout()

        title = QtWidgets.QLabel("AES-256 Encrypted File Storage")
        title.setStyleSheet("font-size: 20px; font-weight: bold; margin-bottom: 10px;")
        layout.addWidget(title)

        # File selection area
        self.file_label = QtWidgets.QLabel("No file selected")
        self.file_label.setStyleSheet("font-size: 14px;")
        layout.addWidget(self.file_label)

        choose_btn = QtWidgets.QPushButton("📁 Choose File")
        choose_btn.clicked.connect(self.choose_file)
        layout.addWidget(choose_btn)

        # Password field
        self.password_input = QtWidgets.QLineEdit()
        self.password_input.setEchoMode(QtWidgets.QLineEdit.Password)
        self.password_input.setPlaceholderText("Enter password")
        layout.addWidget(self.password_input)

        # Encrypt / Decrypt buttons
        button_layout = QtWidgets.QHBoxLayout()
        self.encrypt_btn = QtWidgets.QPushButton("🔐 Encrypt")
        self.encrypt_btn.clicked.connect(self.encrypt_action)
        self.decrypt_btn = QtWidgets.QPushButton("🔓 Decrypt")
        self.decrypt_btn.clicked.connect(self.decrypt_action)
        button_layout.addWidget(self.encrypt_btn)
        button_layout.addWidget(self.decrypt_btn)
        layout.addLayout(button_layout)

        # Status log area
        self.status_box = QtWidgets.QTextEdit()
        self.status_box.setReadOnly(True)
        self.status_box.setStyleSheet("background-color: #f4f4f4;")
        layout.addWidget(self.status_box)

        self.setLayout(layout)

    def choose_file(self):
        file_dialog = QtWidgets.QFileDialog()
        path, _ = file_dialog.getOpenFileName(self, "Select a file")
        if path:
            self.file_path = path
            self.file_label.setText(f"Selected: {os.path.basename(path)}")
            self.log(f"✅ File selected: {path}")

    def log(self, message):
        self.status_box.append(message)

    def encrypt_action(self):
        if not self.file_path or not self.password_input.text():
            self.log("⚠️ Please select a file and enter a password.")
            return
        try:
            enc_name = os.path.basename(self.file_path) + ".enc"
            enc_path = os.path.join("Encrypted", enc_name)
            enc_path, meta = encrypt_file(self.file_path, self.password_input.text())
            os.replace(enc_path, os.path.join("Encrypted", os.path.basename(enc_path)))
            self.log(f"✅ File encrypted: {enc_path}")
        except Exception as e:
            self.log(f"❌ Error: {str(e)}")

    def decrypt_action(self):
        if not self.file_path or not self.password_input.text():
            self.log("⚠️ Please select an encrypted file and enter a password.")
            return
        try:
            dec_path, meta = decrypt_file(self.file_path, self.password_input.text())
            dec_name = os.path.basename(dec_path)
            os.replace(dec_path, os.path.join("Decrypted", dec_name))
            self.log(f"🔓 File decrypted successfully → Decrypted/{dec_name}")
        except Exception as e:
            self.log(f"❌ Error: {str(e)}")

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = SecureFileStorageApp()
    window.show()
    sys.exit(app.exec_())
