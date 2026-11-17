"""User-opened update flow for private GitHub builds; browser owns authentication."""
from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication, QDialog, QLabel, QMessageBox, QPushButton, QVBoxLayout,
    QScrollArea, QWidget, QLayout, QSizePolicy, QCheckBox, QProgressBar,
)
from . import __version__
from .theme import STYLE, PanelHeader, role

# Fixed project destination; never accepts URLs/commands from the avatar or model.
from .update_core import RELEASES_URL
BUILDS_URL = RELEASES_URL


class UpdateWindow(QDialog):
    def __init__(self, owner):
        super().__init__(owner, Qt.WindowType.Tool)
        self.owner = owner
        self.updater=getattr(owner,"updater",None)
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
        intro = QLabel('Seneca checks the official public downloads for newer releases. Installed copies can download, verify and install updates automatically when you are idle. Your private saved data stays on this PC.')
        intro.setWordWrap(True)
        layout.addWidget(intro)
        self.automatic=QCheckBox('Automatically check and install updates when idle')
        self.automatic.setChecked(self.updater.enabled if self.updater else True)
        if self.updater:self.automatic.toggled.connect(self.updater.set_enabled)
        layout.addWidget(self.automatic)
        self.check_time=QLabel('Last checked · Never');self.check_time.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(self.check_time)
        self.install_time=QLabel('');self.install_time.setTextFormat(Qt.TextFormat.PlainText);layout.addWidget(self.install_time)
        self.progress=QProgressBar();self.progress.setRange(0,100);self.progress.hide();layout.addWidget(self.progress)
        self.status = QLabel('No update check has been made.');self.status.setTextFormat(Qt.TextFormat.PlainText);self.status.setWordWrap(True)
        self.status.setAccessibleName('Update status');layout.addWidget(role(self.status,'status'))
        self.scan_button=QPushButton('Check for updates now')
        if self.updater:self.scan_button.clicked.connect(self.updater.check)
        layout.addWidget(self.scan_button)
        self.install_button=QPushButton('Download update')
        self.install_button.setEnabled(False)
        self.install_button.clicked.connect(self.update_now)
        layout.addWidget(self.install_button)
        self.cancel_button=QPushButton('Cancel update download')
        if self.updater:self.cancel_button.clicked.connect(self.updater.cancel)
        layout.addWidget(self.cancel_button)
        self.check_button = QPushButton('Open release downloads in browser')
        role(self.check_button, 'primary')
        self.check_button.clicked.connect(self.open_builds)
        layout.addWidget(self.check_button)
        steps = QLabel(
            '1. Compare the latest GitHub release version with the installed version above. If it is newer, download its Setup.exe under Assets.\n\n'
            '2. Your Windows-protected saved connections, settings, chat and drafts are kept outside the install folder. Quit Seneca before running a downloaded installer manually.\n\n'
            '3. Run the downloaded Setup.exe using the same install folder. You do not need to uninstall first. For a portable copy, extract the full new ZIP into a separate folder and run that copy.'
        )
        steps.setWordWrap(True);steps.hide()
        manual=QPushButton('Manual installation instructions');manual.clicked.connect(lambda:steps.setVisible(not steps.isVisible()));layout.addWidget(manual)
        layout.addWidget(steps)
        self.copy_button = QPushButton('Copy download page link')
        self.copy_button.clicked.connect(self.copy_link)
        layout.addWidget(self.copy_button)
        self.quit_button = QPushButton('Quit Seneca to install update…')
        self.quit_button.clicked.connect(self.quit_for_update)
        layout.addWidget(self.quit_button)
        close = QPushButton('Back to Seneca')
        close.clicked.connect(self.close)
        layout.addWidget(close)
        if self.updater:self.updater.changed.connect(self.refresh);self.refresh()
        for label in content.findChildren(QLabel):
            label.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Minimum)

    def refresh(self):
        service=self.updater
        self.status.setText(service.status)
        from PySide6.QtCore import QDateTime,QLocale
        when=QDateTime.fromString(service.last_checked,Qt.DateFormat.ISODate)
        self.check_time.setText('Last checked · '+(QLocale().toString(when.toLocalTime(),QLocale.FormatType.ShortFormat) if when.isValid() else 'Never'))
        self.install_time.setText('Last successful update · '+service.last_installed if service.last_installed else 'Installed version · '+__version__)
        self.progress.setVisible(service.phase=='downloading')
        self.progress.setValue(service.progress or 0)
        self.scan_button.setEnabled(service.reply is None and service.phase not in {'ready','installing'})
        self.cancel_button.setEnabled(service.phase in {'checking','downloading','ready'})
        self.install_button.setEnabled(service.phase in {'available','ready'} and service.install_directory() is not None)
        self.install_button.setText('Install and restart now' if service.phase=='ready' else 'Download update')

    def update_now(self):
        if self.updater:
            if self.updater.phase=='ready':self.updater.install()
            else:self.updater.download()

    def open_builds(self):
        if QDesktopServices.openUrl(QUrl(BUILDS_URL)):
            self.status.setText('The official public release downloads were opened in your browser.')
        else:
            self.status.setText('Could not open your browser. Copy the download page link below and paste it into your browser.')

    def copy_link(self):
        QApplication.clipboard().setText(BUILDS_URL)
        self.status.setText('Download page link copied. Paste it into your browser to see the public releases.')

    def quit_for_update(self):
        answer = QMessageBox.question(
            self, 'Quit Seneca to update?',
            'Have you downloaded the new installer? Seneca will save your connections, settings, chat and draft before quitting. Run the installer after Seneca closes.',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,
            QMessageBox.StandardButton.Cancel,
        )
        if answer == QMessageBox.StandardButton.Yes:
            if self.owner.save_all() if hasattr(self.owner,'save_all') else True:self.owner.request_quit()
            else:self.status.setText('Could not save your latest data. Update paused; Seneca is still running.')
