"""User-opened update flow for private GitHub builds; browser owns authentication."""
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication, QDialog, QLabel, QMessageBox, QPushButton, QVBoxLayout,
    QScrollArea, QWidget, QLayout, QSizePolicy,
)
from . import __version__
from .theme import STYLE, PanelHeader, role

# Fixed project destination; never accepts URLs/commands from the avatar or model.
BUILDS_URL = 'https://github.com/sebasnyc/project-seneca/actions/workflows/windows-package.yml?query=branch%3Amain+is%3Asuccess'


class UpdateWindow(QDialog):
    def __init__(self, owner):
        super().__init__(owner, Qt.WindowType.Tool)
        self.owner = owner
        self.setWindowTitle('Seneca · Updates')
        self.setStyleSheet(STYLE)
        self.resize(540, 740)
        self.setMinimumSize(400, 360)
        outer = QVBoxLayout(self)
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        outer.addWidget(scroll)
        content = QWidget()
        content.setObjectName("settingsContent")
        scroll.setWidget(content)
        layout = QVBoxLayout(content)
        layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        layout.setContentsMargins(22, 20, 22, 20)
        layout.setSpacing(12)
        layout.addWidget(PanelHeader('Keep Seneca current', 'Updates', 'Your companion, getting better.'))
        self.version = QLabel(f'Installed version · {__version__}')
        layout.addWidget(role(self.version, 'section'))
        intro = QLabel('Updates are private. Check the latest successful Windows build in GitHub using your browser login. Seneca does not check in the background or store your GitHub credentials.')
        intro.setWordWrap(True)
        layout.addWidget(intro)
        self.check_button = QPushButton('Check for updates on GitHub')
        role(self.check_button, 'primary')
        self.check_button.clicked.connect(self.open_builds)
        layout.addWidget(self.check_button)
        steps = QLabel(
            '1. Open the newest successful run and download Seneca-Windows-x64 under Artifacts. Compare the version in its installer filename with the installed version above.\n\n'
            '2. Extract the download. If it is newer, quit Seneca using the button below. Unsaved chats and drafts will be lost.\n\n'
            '3. Run the new Setup.exe using the same install folder. You do not need to uninstall first. For a portable copy, extract the full new ZIP into a separate folder and run that copy.'
        )
        steps.setWordWrap(True)
        layout.addWidget(steps)
        self.status = QLabel('No update check has been made. GitHub shows available builds; Seneca cannot compare private versions automatically.')
        self.status.setTextFormat(Qt.TextFormat.PlainText)
        self.status.setWordWrap(True)
        self.status.setAccessibleName('Update status')
        layout.addWidget(role(self.status, 'status'))
        self.copy_button = QPushButton('Copy download page link')
        self.copy_button.clicked.connect(self.copy_link)
        layout.addWidget(self.copy_button)
        self.quit_button = QPushButton('Quit Seneca to install update…')
        self.quit_button.clicked.connect(self.quit_for_update)
        layout.addWidget(self.quit_button)
        close = QPushButton('Back to Seneca')
        close.clicked.connect(self.close)
        layout.addWidget(close)
        for label in content.findChildren(QLabel):
            label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)

    def open_builds(self):
        if QDesktopServices.openUrl(QUrl(BUILDS_URL)):
            self.status.setText('GitHub was opened in your browser. Sign in if needed, then check the newest successful build. No version comparison has been made in Seneca.')
        else:
            self.status.setText('Could not open your browser. Copy the download page link below and paste it into your browser.')

    def copy_link(self):
        QApplication.clipboard().setText(BUILDS_URL)
        self.status.setText('Download page link copied. Paste it into your browser and sign in to GitHub if needed.')

    def quit_for_update(self):
        answer = QMessageBox.question(
            self, 'Quit Seneca to update?',
            'Have you downloaded the new installer? Quitting ends this session and discards unsaved chats and drafts. Run the installer after Seneca closes.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if answer == QMessageBox.StandardButton.Yes:
            self.owner.request_quit()
